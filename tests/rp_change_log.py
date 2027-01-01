"""Tests for Windows Restore Point change.log files."""

import io
import struct
import unittest

from dtformats import errors
from dtformats import rp_change_log

from tests import data_format as data_format_test
from tests import test_lib


class ChangeLogEntryTest(test_lib.BaseTestCase):
    """Windows Restore Point change log entry tests."""

    def testInitialize(self):
        """Tests the __init__ function."""
        change_log_entry = rp_change_log.ChangeLogEntry()
        self.assertIsNotNone(change_log_entry)


class RestorePointChangeLogFileTest(test_lib.BaseTestCase):
    """Windows Restore Point change.log file tests."""

    # pylint: disable=protected-access

    def testDebugPrintChangeLogEntryRecord(self):
        """Tests the _DebugPrintChangeLogEntryRecord function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = rp_change_log.RestorePointChangeLogFile(output_writer=output_writer)

        data_type_map = test_file._GetDataTypeMap("rp_change_log_entry")

        change_log_entry_record = data_type_map.CreateStructureValues(
            entry_flags=1,
            entry_type=2,
            file_attribute_flags=3,
            process_name_size=4,
            record_size=5,
            record_type=6,
            sequence_number=7,
            signature=8,
            unknown1=9,
            unknown2=10,
        )

        test_file._DebugPrintChangeLogEntryRecord(change_log_entry_record)

    def testDebugPrintFileHeader(self):
        """Tests the _DebugPrintFileHeader function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = rp_change_log.RestorePointChangeLogFile(output_writer=output_writer)

        data_type_map = test_file._GetDataTypeMap("rp_change_log_file_header")

        file_header = data_type_map.CreateStructureValues(
            format_version=1, record_size=2, record_type=3, signature=4
        )

        test_file._DebugPrintFileHeader(file_header)

    def testDebugPrintRecordHeader(self):
        """Tests the _DebugPrintRecordHeader function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = rp_change_log.RestorePointChangeLogFile(output_writer=output_writer)

        data_type_map = test_file._GetDataTypeMap("rp_change_log_record_header")

        record_header = data_type_map.CreateStructureValues(
            record_size=1, record_type=2
        )

        test_file._DebugPrintRecordHeader(record_header)

    # TODO: add tests for _ReadChangeLogEntries.
    # TODO: add tests for _ReadChangeLogEntry.
    # TODO: add tests for _ReadFileHeader.
    # TODO: add tests for _ReadRecord.
    # TODO: add tests for _ReadVolumePath.

    def testReadFileObject(self):
        """Tests the ReadFileObject."""
        output_writer = test_lib.TestOutputWriter()
        test_file = rp_change_log.RestorePointChangeLogFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["change.log.1"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)


class RestorePointChangeLogFileRecordTest(test_lib.BaseTestCase):
    """Windows Restore Point change.log record tests."""

    # pylint: disable=protected-access

    _SIGNATURE = 0xABCDEF12

    def _CreateEntry(
        self, record_size=None, record_type=1, signature=_SIGNATURE, copy_size=None
    ):
        """Creates change log entry data.

        Args:
          record_size (Optional[int]): record size, where None represents the
              actual size.
          record_type (Optional[int]): record type.
          signature (Optional[int]): signature.
          copy_size (Optional[int]): copy of record size, where None represents
              the record size.

        Returns:
          bytes: change log entry data.
        """
        process_name = "a.exe\x00".encode("utf-16-le")
        # Sub records: secondary path (4), backup filename (5) and short name (9).
        sub_records = b""
        for sub_record_type, string in ((4, "second"), (5, "backup"), (9, "short")):
            value_data = f"{string:s}\x00".encode("utf-16-le")
            sub_records += struct.pack("<II", 8 + len(value_data), sub_record_type)
            sub_records += value_data

        size = 72 + len(process_name) + len(sub_records) + 4
        if record_size is None:
            record_size = size

        header = struct.pack(
            "<IIIIIIQ32sII",
            record_size,
            record_type,
            signature,
            0x00000020,
            0x00000002,
            0x20,
            42,
            b"",
            len(process_name),
            0,
        )
        if copy_size is None:
            copy_size = record_size

        return b"".join(
            [header, process_name, sub_records, struct.pack("<I", copy_size)]
        )

    def testReadChangeLogEntry(self):
        """Tests the _ReadChangeLogEntry function with sub records."""
        output_writer = test_lib.TestOutputWriter()
        test_file = rp_change_log.RestorePointChangeLogFile(
            debug=True, output_writer=output_writer
        )

        data = self._CreateEntry()
        file_object = io.BytesIO(data)
        change_log_entry = test_file._ReadChangeLogEntry(file_object)

        self.assertEqual(change_log_entry.sequence_number, 42)
        self.assertEqual(change_log_entry.entry_type, 0x00000020)
        self.assertEqual(file_object.tell(), len(data))

        output = "".join(output_writer.output)
        self.assertIn("\tCHANGE_LOG_ENTRYTYPES_FILECREATE\n", output)
        self.assertIn("\tCHANGE_LOG_ENTRYFLAGS_SECONDPATH\n", output)
        self.assertIn(": 1 (RecordTypeLogEntry)\n", output)
        self.assertRegex(output, "Secondary path\t+: second")
        self.assertRegex(output, "Backup filename\t+: backup")
        self.assertRegex(output, "Short filename\t+: short")

    def testReadChangeLogEntryWithUnsupportedValues(self):
        """Tests the _ReadChangeLogEntry function with unsupported values."""
        test_file = rp_change_log.RestorePointChangeLogFile()

        for data, error_message in (
            (self._CreateEntry(record_type=2), "record type: 2"),
            (self._CreateEntry(signature=1), "file signature"),
            (self._CreateEntry(copy_size=1), "Record size mismatch"),
            (self._CreateEntry()[:74], "change log entry record"),
        ):
            with self.assertRaisesRegex(errors.ParseError, error_message):
                test_file._ReadChangeLogEntry(io.BytesIO(data))

    def testReadChangeLogEntryWithCutCopyOfRecordSize(self):
        """Tests the _ReadChangeLogEntry function without copy of record size."""

        class TestChangeLogFile(
            data_format_test.ErrorDataTypeMapMixin,
            rp_change_log.RestorePointChangeLogFile,
        ):
            """Change log file where the copy of record size cannot be mapped."""

            _error_data_type_maps = ("uint32le",)

        test_file = TestChangeLogFile()

        with self.assertRaisesRegex(errors.ParseError, "copy of record size"):
            test_file._ReadChangeLogEntry(io.BytesIO(self._CreateEntry()))

        data = struct.pack("<IIII", 32, 0, self._SIGNATURE, 2)
        data += struct.pack("<II4sI", 12, 2, "C\x00".encode("utf-16-le"), 32)
        with self.assertRaisesRegex(errors.ParseError, "copy of record size"):
            test_file._ReadFileHeader(io.BytesIO(data))

    def testReadFileHeaderWithValues(self):
        """Tests the _ReadFileHeader function with supported and other values."""

        def CreateData(signature=self._SIGNATURE, record_type=0, version=2, copy=36):
            """Creates file header data.

            Args:
              signature (Optional[int]): signature.
              record_type (Optional[int]): record type.
              version (Optional[int]): format version.
              copy (Optional[int]): copy of record size.

            Returns:
              bytes: file header data.
            """
            data = struct.pack("<IIII", 36, record_type, signature, version)
            volume_path = "C:\x00".encode("utf-16-le")
            return data + struct.pack("<II6s2xI", 16, 2, volume_path, copy)

        output_writer = test_lib.TestOutputWriter()
        test_file = rp_change_log.RestorePointChangeLogFile(
            debug=True, output_writer=output_writer
        )
        test_file._ReadFileHeader(io.BytesIO(CreateData()))

        output = "".join(output_writer.output)
        self.assertRegex(output, "Volume path\t+: C:")
        self.assertRegex(output, "Copy of record size\t+: 36")

        for data, error_message in (
            (CreateData(signature=1), "file signature"),
            (CreateData(record_type=1), "record type: 1"),
            (CreateData(version=3), "format version: 3"),
            (CreateData(copy=35), "Record size mismatch"),
        ):
            with self.assertRaisesRegex(errors.ParseError, error_message):
                test_file._ReadFileHeader(io.BytesIO(data))

    def testReadRecordAndVolumePathWithInvalidData(self):
        """Tests the _ReadRecord and _ReadVolumePath functions with invalid data."""
        test_file = rp_change_log.RestorePointChangeLogFile()

        with self.assertRaisesRegex(errors.ParseError, "record header"):
            test_file._ReadRecord(b"\x01\x02", 0)

        # A secondary path record without an end-of-string character.
        with self.assertRaisesRegex(errors.ParseError, "UTF-16 string"):
            test_file._ReadRecord(struct.pack("<II2s", 10, 4, b"a\x00"), 0)

        # An empty record size ends the sub records.
        self.assertEqual(test_file._ReadRecord(struct.pack("<IIII", 0, 6, 0, 0), 0), 0)

        with self.assertRaisesRegex(errors.ParseError, "volume path record"):
            test_file._ReadVolumePath(b"\x01\x02", 16)

        with self.assertRaisesRegex(errors.ParseError, "record type: 3"):
            test_file._ReadVolumePath(struct.pack("<II2s", 10, 3, b""), 16)

    def testReadChangeLogEntryWithEmptySubRecord(self):
        """Tests the _ReadChangeLogEntry function with an empty sub record."""

        class TestChangeLogFile(rp_change_log.RestorePointChangeLogFile):
            """Change log file that records the sub record offsets."""

            def __init__(self):
                """Initializes a change log file for testing."""
                super().__init__()
                self.sub_record_offsets = []

            def _ReadRecord(self, record_data, record_data_offset):
                """Records the offset and returns an empty record size.

                Args:
                  record_data (bytes): record data.
                  record_data_offset (int): offset of the record data.

                Returns:
                  int: record size, which is always 0.
                """
                self.sub_record_offsets.append(record_data_offset)
                return 0

        test_file = TestChangeLogFile()
        test_file._ReadChangeLogEntry(io.BytesIO(self._CreateEntry()))

        self.assertEqual(test_file.sub_record_offsets, [12])


if __name__ == "__main__":
    unittest.main()
