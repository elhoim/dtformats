"""Tests for LevelDB database files."""

import io
import os
import struct
import tempfile
import unittest

import snappy
import zstd

from dtformats import errors
from dtformats import leveldb

from tests import data_format as data_format_test
from tests import test_lib


class LevelDBDatabaseFileTest(test_lib.BaseTestCase):
    """LevelDB database file tests."""

    # pylint: disable=protected-access

    def testReadVariableSizeInteger(self):
        """Tests the _ReadVariableSizeInteger function."""
        test_file = leveldb.LevelDBDatabaseFile()

        integer_value, bytes_read = test_file._ReadVariableSizeInteger(b"\x01")
        self.assertEqual(integer_value, 1)
        self.assertEqual(bytes_read, 1)

        integer_value, bytes_read = test_file._ReadVariableSizeInteger(b"\x96\x01")
        self.assertEqual(integer_value, 150)
        self.assertEqual(bytes_read, 2)


class LevelDBDatabaseLogFileTest(test_lib.BaseTestCase):
    """LevelDB write ahead log (.log) file tests."""

    # pylint: disable=protected-access

    def _CreateBlock(self, record_type, record_data):
        """Creates a log block.

        Args:
          record_type (int): record type.
          record_data (bytes): record data.

        Returns:
          bytes: log block data.
        """
        return struct.pack("<IHB", 0, len(record_data), record_type) + record_data

    def _ReadFile(self, data):
        """Reads log file data with debug output.

        Args:
          data (bytes): file data.

        Returns:
          str: debug output.
        """
        output_writer = test_lib.TestOutputWriter()
        test_file = leveldb.LevelDBDatabaseLogFile(
            debug=True, output_writer=output_writer
        )
        test_file._file_size = len(data)
        test_file.ReadFileObject(io.BytesIO(data))

        return "".join(output_writer.output)

    def testReadFileObject(self):
        """Tests the ReadFileObject function."""
        # A value (1) with key and value and a deletion (0) with a key.
        record_data = struct.pack("<QI", 7, 2) + b"\x01\x03key\x05value\x00\x03old"

        output = self._ReadFile(
            self._CreateBlock(2, record_data[:10])
            + self._CreateBlock(3, record_data[10:15])
            + self._CreateBlock(4, record_data[15:])
        )

        self.assertEqual(output.count("Reading block at offset"), 3)
        self.assertRegex(output, "Value type\t+: 1 \\(kTypeValue\\)")
        self.assertRegex(output, "Value type\t+: 0 \\(kTypeDeletion\\)")
        self.assertRegex(output, "Value size\t+: 5")
        self.assertEqual(output.count("Key size"), 2)

    def testReadFileObjectWithPageTrailer(self):
        """Tests the ReadFileObject function with a trailer at the end of a page."""
        record_data = struct.pack("<QI", 1, 1) + b"\x00\x01k"
        # The first block is filled with a key so that 3 bytes of padding remain at
        # the end of the 32 KiB page: 7 bytes block header, 12 bytes value header,
        # 1 byte value type and 3 bytes key size.
        key_size = (32 * 1024) - 3 - 7 - 12 - 1 - 3
        first_record_data = b"".join(
            [
                struct.pack("<QI", 1, 1),
                b"\x00",
                test_lib.CreateLevelDBVariableSizeInteger(key_size),
                bytes(key_size),
            ]
        )
        data = self._CreateBlock(1, first_record_data) + bytes(3)
        self.assertEqual(len(data), 32 * 1024)

        output = self._ReadFile(data + self._CreateBlock(1, record_data))

        self.assertIn("Reading block at offset: 32768 (0x00008000)", output)
        # The padding is not read as a block.
        self.assertEqual(output.count("Reading block at offset"), 2)

    def testReadRecordWithUnsupportedValueType(self):
        """Tests the _ReadRecord function with an unsupported value type."""
        test_file = leveldb.LevelDBDatabaseLogFile()
        record_data = struct.pack("<QI", 1, 1) + b"\x02"

        with self.assertRaisesRegex(errors.ParseError, "value type: 2"):
            test_file._ReadRecord(0, record_data, len(record_data))


class LevelDBDatabaseDescriptorFileTest(test_lib.BaseTestCase):
    """LevelDB descriptor file tests."""

    # pylint: disable=protected-access

    def testReadRecord(self):
        """Tests the _ReadRecord function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = leveldb.LevelDBDatabaseDescriptorFile(
            debug=True, output_writer=output_writer
        )
        data = b"".join(
            [
                b"\x01\x04comp",
                b"\x02\x0b",
                b"\x03\x0c",
                b"\x04\x0d",
                b"\x05\x01\x02ck",
                b"\x06\x02\x0e",
                b"\x07\x03\x0f\x10\x02sm\x02lg",
                b"\x09\x11",
            ]
        )
        test_file._ReadRecord(0, data, len(data))

        output = "".join(output_writer.output)
        for description, value in (
            ("Name string", "comp"),
            ("Log number", "11"),
            ("Next file number", "12"),
            ("Last sequence number", "13"),
            ("File size", "16"),
            ("Previous log number", "17"),
        ):
            self.assertRegex(output, f"{description:s}\t+: {value:s}\n")

        self.assertRegex(output, "File number\t+: 14\n")
        self.assertRegex(output, "Value tag\t+: 7 \\(kNewFile\\)")
        self.assertEqual(output.count("Value tag"), 8)

    def testReadRecordWithUnsupportedValueTag(self):
        """Tests the _ReadRecord function with an unsupported value tag."""
        test_file = leveldb.LevelDBDatabaseDescriptorFile()

        with self.assertRaisesRegex(errors.ParseError, "value tag: 8"):
            test_file._ReadRecord(0, b"\x08", 1)


class LevelDBDatabaseTableFileTest(test_lib.BaseTestCase):
    """LevelDB database sorted tables (.ldb) file tests."""

    # pylint: disable=protected-access

    def _ReadEntries(self, data, output_writer=None):
        """Reads the table entries of table file data.

        Args:
          data (bytes): file data.
          output_writer (Optional[OutputWriter]): output writer.

        Returns:
          list[LevelDBDatabaseTableEntry]: table entries.
        """
        test_file = leveldb.LevelDBDatabaseTableFile(
            debug=bool(output_writer), output_writer=output_writer
        )
        with tempfile.TemporaryDirectory() as temp_directory:
            path = os.path.join(temp_directory, "000005.ldb")
            with open(path, "wb") as file_object:
                file_object.write(data)

            test_file.Open(path)
            try:
                return list(test_file.ReadTableEntries())
            finally:
                test_file.Close()

    def _CreateDataBlock(self):
        """Creates data block data where the second key shares a prefix.

        Returns:
          bytes: data block data.
        """
        return test_lib.CreateLevelDBTableBlock(
            [
                (0, b"apple" + struct.pack("<Q", 5 << 8 | 1), b"fruit"),
                (3, b"ly" + struct.pack("<Q", 6 << 8), b""),
            ]
        )

    def testReadTableEntries(self):
        """Tests the ReadTableEntries function."""
        data_block = self._CreateDataBlock()

        for compression_type, stored_data in (
            (0, data_block),
            (1, snappy.compress(data_block)),
            (2, zstd.compress(data_block)),
        ):
            output_writer = test_lib.TestOutputWriter()
            entries = self._ReadEntries(
                test_lib.CreateLevelDBTableFile(
                    stored_data, compression_type=compression_type
                ),
                output_writer=output_writer,
            )

            self.assertEqual([entry.key for entry in entries], [b"apple", b"apply"])
            self.assertEqual([entry.sequence_number for entry in entries], [5, 6])
            self.assertEqual([entry.value_type for entry in entries], [1, 0])
            self.assertEqual([entry.value for entry in entries], [b"fruit", b""])

            output = "".join(output_writer.output)
            self.assertIn("Metaindex block data", output)
            self.assertRegex(output, "Restart values\t+: 0\n")
            self.assertRegex(output, "Entry: 1 shared key data size\t+: 3")

    def testReadTableEntriesWithInvalidData(self):
        """Tests the ReadTableEntries function with invalid data."""
        data = test_lib.CreateLevelDBTableFile(
            self._CreateDataBlock(), compression_type=3
        )
        with self.assertRaisesRegex(errors.ParseError, "compression type: 3"):
            self._ReadEntries(data)

        data_block = test_lib.CreateLevelDBTableBlock([(0, b"short", b"")])
        data = test_lib.CreateLevelDBTableFile(data_block)
        with self.assertRaisesRegex(errors.ParseError, "key data size: 5"):
            self._ReadEntries(data)

    def testReadTableWithMappingError(self):
        """Tests the _ReadTable function with a restart values mapping error."""

        class TestTableFile(
            data_format_test.ErrorDataTypeMapMixin, leveldb.LevelDBDatabaseTableFile
        ):
            """LevelDB table file where the restart values cannot be mapped."""

            _error_data_type_maps = ("array_of_uint32le",)

        test_file = TestTableFile()
        data = test_lib.CreateLevelDBTableBlock([]) + bytes(5)
        table = test_file._ReadTable(io.BytesIO(data), 0, len(data) - 5, "Data")

        with self.assertRaisesRegex(errors.ParseError, "restart values"):
            next(table)


if __name__ == "__main__":
    unittest.main()
