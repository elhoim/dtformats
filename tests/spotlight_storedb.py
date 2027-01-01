"""Tests for Apple Spotlight store database files."""

import io
import os
import struct
import tempfile
import unittest
import zlib

import lz4.block

from dtformats import errors
from dtformats import spotlight_storedb

from tests import data_format as data_format_test
from tests import test_lib


class SpotlightStoreDatabaseFileTest(test_lib.BaseTestCase):
    """Apple Spotlight store database file tests."""

    # pylint: disable=protected-access

    # TODO: add test for _ReadFileHeader
    # TODO: add test for _ReadMapPages
    # TODO: add test for _ReadPropertyPage
    # TODO: add test for _ReadPropertyPages
    # TODO: add test for _ReadPropertyPageValues

    def testReadVariableSizeInteger(self):
        """Tests the _ReadVariableSizeInteger function."""
        test_file = spotlight_storedb.SpotlightStoreDatabaseFile()

        integer_value, bytes_read = test_file._ReadVariableSizeInteger(b"\x24")
        self.assertEqual(integer_value, 36)
        self.assertEqual(bytes_read, 1)

        integer_value, bytes_read = test_file._ReadVariableSizeInteger(b"\x80\x24")
        self.assertEqual(integer_value, 36)
        self.assertEqual(bytes_read, 2)

        integer_value, bytes_read = test_file._ReadVariableSizeInteger(b"\xc0\x00\x24")
        self.assertEqual(integer_value, 36)
        self.assertEqual(bytes_read, 3)

        integer_value, bytes_read = test_file._ReadVariableSizeInteger(
            b"\xe0\x00\x00\x24"
        )
        self.assertEqual(integer_value, 36)
        self.assertEqual(bytes_read, 4)

        integer_value, bytes_read = test_file._ReadVariableSizeInteger(
            b"\xf0\x00\x00\x00\x24"
        )
        self.assertEqual(integer_value, 36)
        self.assertEqual(bytes_read, 5)

        integer_value, bytes_read = test_file._ReadVariableSizeInteger(
            b"\xf1\x02\x03\x04\x05"
        )
        self.assertEqual(integer_value, 4328719365)
        self.assertEqual(bytes_read, 5)

        integer_value, bytes_read = test_file._ReadVariableSizeInteger(
            b"\xf8\x00\x00\x00\x00\x24"
        )
        self.assertEqual(integer_value, 36)
        self.assertEqual(bytes_read, 6)

        integer_value, bytes_read = test_file._ReadVariableSizeInteger(
            b"\xfc\x00\x00\x00\x00\x00\x24"
        )
        self.assertEqual(integer_value, 36)
        self.assertEqual(bytes_read, 7)

        integer_value, bytes_read = test_file._ReadVariableSizeInteger(
            b"\xfe\x00\x00\x00\x00\x00\x00\x24"
        )
        self.assertEqual(integer_value, 36)
        self.assertEqual(bytes_read, 8)

        integer_value, bytes_read = test_file._ReadVariableSizeInteger(
            b"\xff\x00\x00\x00\x00\x00\x00\x00\x24"
        )
        self.assertEqual(integer_value, 36)
        self.assertEqual(bytes_read, 9)

        integer_value, bytes_read = test_file._ReadVariableSizeInteger(
            b"\xff\x01\x02\x03\x04\x05\x06\x07\x08"
        )
        self.assertEqual(integer_value, 72623859790382856)
        self.assertEqual(bytes_read, 9)

    def testReadFileObject(self):
        """Tests the ReadFileObject function."""
        test_file_path = self._GetTestFilePath(["store.db"])
        self._SkipIfPathNotExists(test_file_path)

        output_writer = test_lib.TestOutputWriter()
        test_file = spotlight_storedb.SpotlightStoreDatabaseFile(
            debug=False, output_writer=output_writer
        )

        test_file.Open(test_file_path)


def _CreatePropertyPage(table_type, values_data, next_block_number=0):
    """Creates a property page of 4096 bytes.

    Args:
      table_type (int): property table type.
      values_data (bytes): page values data.
      next_block_number (Optional[int]): block number of the next page.

    Returns:
      bytes: page data.
    """
    values_data = struct.pack("<IQ", next_block_number, 0) + values_data
    # The parser reads values up to the used page size - 20.
    header = struct.pack("<4sIIII", b"2pbd", 4096, 20 + len(values_data), table_type, 0)
    return (header + values_data).ljust(4096, b"\x00")


def _CreateRecordPage(records_data, table_type=0x09, uncompressed_size=0):
    """Creates a record page of 4096 bytes.

    Args:
      records_data (bytes): records data, which can be compressed.
      table_type (Optional[int]): property table type.
      uncompressed_size (Optional[int]): uncompressed page size, where 0
          represents the data is not compressed.

    Returns:
      bytes: page data.
    """
    page_size = 20 + len(records_data)
    header = struct.pack(
        "<4sIIII", b"2pbd", page_size, page_size, table_type, uncompressed_size
    )
    return (header + records_data).ljust(4096, b"\x00")


def _CreateRecord(identifier, attributes_data):
    """Creates a record.

    Args:
      identifier (int): identifier, which must be less than 128.
      attributes_data (bytes): metadata attributes data.

    Returns:
      bytes: record data.
    """
    # Identifier, flags, item identifier, parent identifier and update time.
    data = bytes([identifier, 0, 3, 1, 5]) + attributes_data
    return struct.pack("<I", len(data)) + data


def _CreateStoreFile(record_page, block_numbers=(2, 3, 4, 5, 6)):
    """Creates a store database file.

    Args:
      record_page (bytes): record page.
      block_numbers (Optional[tuple[int]]): block numbers of the metadata types,
          metadata values, unknown, lists and localized strings pages.

    Returns:
      bytes: file data.
    """
    header = struct.pack(
        "<4s8I3I5I256s256s",
        b"8tsd",
        *([0] * 8),
        4096,
        4096,
        4096,
        *block_numbers,
        b"",
        b"/store.db",
    )
    map_page = struct.pack("<4sIIII", b"2mbd", 4096, 1, 0, 0)
    map_page += struct.pack("<QII", 0, 7, 0)

    metadata_types = b"".join(
        struct.pack("<IBB", index, value_type, property_type) + key_name + b"\x00"
        for index, value_type, property_type, key_name in (
            (1, 0x00, 0, b"flag"),
            (2, 0x0F, 0, b"value"),
            (3, 0x0F, 2, b"list"),
            (4, 0x0F, 3, b"localized"),
            (5, 0x0B, 0, b"name"),
        )
    )
    metadata_values = b"".join(
        struct.pack("<I", index) + value_name + b"\x00"
        for index, value_name in ((1, b"first"), (2, b"second"))
    )
    # Each index value consists of: table index, index size, padding and values.
    metadata_lists = struct.pack("<IB2I", 1, 8, 1, 2)
    localized_strings = struct.pack("<IBxI", 1, 5, 2)

    pages = [
        header.ljust(4096, b"\x00"),
        map_page.ljust(4096, b"\x00"),
        _CreatePropertyPage(0x11, metadata_types),
        _CreatePropertyPage(0x21, metadata_values),
        _CreatePropertyPage(0x41, b""),
        _CreatePropertyPage(0x81, metadata_lists),
        _CreatePropertyPage(0x81, localized_strings),
        record_page,
    ]
    return b"".join(pages)


# Relative metadata attribute type indexes followed by the values.
_ATTRIBUTES_DATA = b"".join(
    [
        b"\x01\x01",
        b"\x01\x01",
        b"\x01\x01",
        b"\x01\x01",
        b"\x01\x05file\x00",
    ]
)


class SpotlightStoreDatabaseFileFormatTest(test_lib.BaseTestCase):
    """Apple Spotlight store database file format tests."""

    # pylint: disable=protected-access

    def _CheckMetadataItem(self, metadata_item):
        """Checks the values of the test metadata item.

        Args:
          metadata_item (SpotlightStoreMetadataItem): metadata item.
        """
        self.assertEqual(metadata_item.identifier, 2)
        self.assertEqual(metadata_item.item_identifier, 3)
        self.assertEqual(metadata_item.parent_identifier, 1)
        self.assertEqual(metadata_item.last_update_time, 5)

        values = {
            key: attribute.value for key, attribute in metadata_item.attributes.items()
        }
        self.assertEqual(
            values,
            {
                "flag": 1,
                "name": "file",
                "value": "first",
                "list": ["first", "second"],
                "localized": "second",
            },
        )

    def _CheckStoreFile(self, record_page, debug=False):
        """Writes a store database file and checks its metadata item.

        Args:
          record_page (bytes): record page.
          debug (Optional[bool]): True if debug information should be written.

        Returns:
          str: debug output.
        """
        output_writer = test_lib.TestOutputWriter()
        test_file = spotlight_storedb.SpotlightStoreDatabaseFile(
            debug=debug, output_writer=output_writer
        )
        with tempfile.TemporaryDirectory() as temp_directory:
            path = os.path.join(temp_directory, "store.db")
            with open(path, "wb") as file_object:
                file_object.write(_CreateStoreFile(record_page))

            test_file.Open(path)
            try:
                self.assertEqual(test_file.number_of_metadata_items, 1)
                self.assertIsNone(test_file.GetMetadataItemByIdentifier(99))
                self._CheckMetadataItem(test_file.GetMetadataItemByIdentifier(2))

                # Read the record page again when it is not cached.
                test_file._record_pages_cache = {}
                self._CheckMetadataItem(test_file.GetMetadataItemByIdentifier(2))

            finally:
                test_file.Close()

        return "".join(output_writer.output)

    def testReadFileObjectWithPropertyPages(self):
        """Tests the ReadFileObject function with property pages."""
        records_data = _CreateRecord(2, _ATTRIBUTES_DATA)

        output = self._CheckStoreFile(_CreateRecordPage(records_data), debug=True)

        self.assertRegex(output, "File system identifier\t+: 2\n")
        self.assertRegex(output, "Parent identifier\t+: 1\n")
        self.assertRegex(output, "Last update time\t+: 1970-01-01 00:00:00.000005")
        self.assertRegex(output, "Value: 2\t+: second\n")
        self.assertRegex(output, "Localized string\t+: second\n")
        self.assertRegex(output, "Values list\t+: ")

    def testReadFileObjectWithCompressedPages(self):
        """Tests the ReadFileObject function with compressed record pages."""
        records_data = _CreateRecord(2, _ATTRIBUTES_DATA)
        size = len(records_data)

        self._CheckStoreFile(
            _CreateRecordPage(zlib.compress(records_data), uncompressed_size=size)
        )

        # A compressed, an uncompressed and the end of blocks marker.
        first_block = lz4.block.compress(records_data[:10], store_size=False)
        lz4_data = b"".join(
            [
                struct.pack("<4sII", b"bv41", 10, len(first_block)),
                first_block,
                struct.pack("<4sI", b"bv4-", size - 10),
                records_data[10:],
                b"bv4$",
            ]
        )
        record_page = _CreateRecordPage(
            lz4_data, table_type=0x1009, uncompressed_size=size
        )
        output = self._CheckStoreFile(record_page, debug=True)
        self.assertIn("LZ4 block marker", output)

    def testReadRecordPageWithUnsupportedValues(self):
        """Tests the _ReadRecordPage function with unsupported values."""
        output_writer = test_lib.TestOutputWriter()
        test_file = spotlight_storedb.SpotlightStoreDatabaseFile(
            debug=True, output_writer=output_writer
        )

        page = _CreateRecordPage(b"\x00" * 16, uncompressed_size=16)
        with self.assertRaisesRegex(errors.ParseError, "compression type"):
            test_file._ReadRecordPage(io.BytesIO(page), 0)

        page = _CreateRecordPage(b"", table_type=0x11)
        with self.assertRaisesRegex(errors.ParseError, "table type: 0x00000011"):
            test_file._ReadRecordPage(io.BytesIO(page), 0)

        page = _CreatePropertyPage(0x09, b"")
        with self.assertRaisesRegex(errors.ParseError, "table type: 0x00000009"):
            test_file._ReadPropertyPage(io.BytesIO(page), 0, {})

    def testReadPropertyPages(self):
        """Tests the _ReadPropertyPages function with a next page."""
        data = b"".join(
            [
                bytes(4096),
                _CreatePropertyPage(
                    0x21, struct.pack("<I2s", 1, b"a"), next_block_number=2
                ),
                _CreatePropertyPage(0x21, struct.pack("<I2s", 2, b"b")),
            ]
        )
        test_file = spotlight_storedb.SpotlightStoreDatabaseFile()
        property_table = {}

        test_file._ReadPropertyPages(io.BytesIO(data), 1, property_table)

        self.assertEqual(
            {index: value.value_name for index, value in property_table.items()},
            {1: "a", 2: "b"},
        )

    def testDecompressLZ4Errors(self):
        """Tests the LZ4 decompression functions with invalid data."""
        test_file = spotlight_storedb.SpotlightStoreDatabaseFile()

        with self.assertRaisesRegex(errors.ParseError, "start of LZ4 block"):
            test_file._DecompressLZ4Block(0, b"bv4x" + bytes(8), None)

        with self.assertRaisesRegex(errors.ParseError, "end of LZ4 block"):
            test_file._DecompressLZ4PageData(
                struct.pack("<4sI", b"bv4-", 4) + b"data", 0
            )

    def testReadWithMappingErrors(self):
        """Tests the read functions with data type maps that error."""

        class TestStoreDatabaseFile(
            data_format_test.ErrorDataTypeMapMixin,
            spotlight_storedb.SpotlightStoreDatabaseFile,
        ):
            """Store database file with a data type map that errors."""

            def __init__(self, error_name):
                """Initializes a store database file for testing.

                Args:
                  error_name (str): name of the data type map that errors.
                """
                super().__init__()
                self._error_data_type_maps = (error_name,)

        test_file = TestStoreDatabaseFile("spotlight_store_db_lz4_block_header")
        with self.assertRaisesRegex(errors.ParseError, "LZ4 block header"):
            test_file._DecompressLZ4Block(0, bytes(12), None)

        test_file = TestStoreDatabaseFile("spotlight_store_db_record")
        with self.assertRaisesRegex(errors.ParseError, "map record at offset"):
            test_file._ReadRecordHeader(bytes(12), 0)

        page_header = (
            spotlight_storedb.SpotlightStoreDatabaseFile()
            ._GetDataTypeMap("spotlight_store_db_property_page_header")
            .CreateStructureValues(property_table_type=0x21, used_page_size=40)
        )
        page_data = bytes(12) + struct.pack("<IBI", 1, 4, 1)

        for name, error_message in (
            ("spotlight_store_db_property_value81", "property value data"),
            ("spotlight_store_db_index_values", "index data"),
        ):
            test_file = TestStoreDatabaseFile(name)
            with self.assertRaisesRegex(errors.ParseError, error_message):
                test_file._ReadIndexPageValues(page_header, page_data, {})

        test_file = TestStoreDatabaseFile("spotlight_store_db_property_value21")
        with self.assertRaisesRegex(errors.ParseError, "property value data"):
            test_file._ReadMetadataAttributePageValues(page_header, page_data, {})

        for function, name, data, error_message in (
            ("Byte", "array_of_byte", b"\x00", "byte values"),
            ("Float32", "array_of_float32", bytes(4), "32-bit floating-point"),
            ("Float64", "array_of_float64", bytes(8), "64-bit floating-point"),
            ("String", "array_of_cstring", b"\x02a\x00", "string values"),
        ):
            test_file = TestStoreDatabaseFile(name)
            read_function = getattr(
                test_file, f"_ReadMetadataAttribute{function:s}Value"
            )

            with self.assertRaisesRegex(errors.ParseError, error_message):
                read_function(0, data)

    def testReadMetadataAttribute(self):
        """Tests the _ReadMetadataAttribute function with the value types."""
        output_writer = test_lib.TestOutputWriter()
        test_file = spotlight_storedb.SpotlightStoreDatabaseFile(
            debug=True, output_writer=output_writer
        )
        data_type_map = test_file._GetDataTypeMap("spotlight_store_db_property_value11")

        float32_data = struct.pack("<ff", 1.5, 2.5)
        float64_data = struct.pack("<dd", 1.5, 8000000000.0)
        for value_type, property_type, data, value, bytes_read in (
            (0x02, 0, b"\x07", 7, 1),
            (0x06, 0, b"\x08", 8, 1),
            (0x07, 0, b"\x09", 9, 1),
            (0x08, 0, b"\x0a", 10, 1),
            (0x08, 2, b"\x02\x01\x02", (1, 2), 3),
            (0x09, 0, float32_data[:4], 1.5, 4),
            (0x09, 2, b"\x08" + float32_data, (1.5, 2.5), 9),
            (0x0A, 0, float64_data[:8], 1.5, 8),
            (0x0A, 2, b"\x10" + float64_data, (1.5, 8000000000.0), 17),
            (0x0B, 2, b"\x04a\x00b\x00", ("a", "b"), 5),
            (0x0B, 3, b"\x06a\x16\x02en\x00", "a", 7),
            (0x0C, 0, struct.pack("<d", 1.0), 1.0, 8),
            (0x0C, 0, float64_data[8:], 8000000000.0, 8),
            (0x0C, 2, b"\x10" + float64_data, (1.5, 8000000000.0), 17),
            (0x0E, 0, b"\x02\xab\xcd", b"\xab\xcd", 3),
            (0x01, 0, b"\x01", None, 0),
        ):
            metadata_type = data_type_map.CreateStructureValues(
                key_name="key",
                property_type=property_type,
                table_index=1,
                value_type=value_type,
            )
            metadata_attribute, size = test_file._ReadMetadataAttribute(
                metadata_type, data
            )

            result = metadata_attribute.value
            if isinstance(result, list):
                result = tuple(result)

            self.assertEqual((result, size), (value, bytes_read))
            self.assertEqual(metadata_attribute.value_type, value_type)

        output = "".join(output_writer.output)
        self.assertRegex(output, "Date and time\t+: 2001-01-01 00:00:01")
        self.assertRegex(output, "Floating-point\t+: 8000000000.000000\n")
        self.assertRegex(output, "Byte: 1\t+: 2\n")
        self.assertRegex(output, "String: 1\t+: b\n")
        self.assertRegex(output, "Floating-point: 1\t+: 2.500000\n")
        self.assertIn("Binary data:", output)

        metadata_type = data_type_map.CreateStructureValues(
            key_name="kMDStoreAccumulatedSizes",
            property_type=0,
            table_index=1,
            value_type=0x0E,
        )
        metadata_attribute, size = test_file._ReadMetadataAttribute(
            metadata_type, b"\x01\x02"
        )
        self.assertEqual((metadata_attribute.value, size), (b"\x01\x02", 2))

        # A list of variable size integers, of which the data size is 2 bytes.
        values, size = test_file._ReadMetadataAttributeVariableSizeIntegerValue(
            2, b"\x02\x03\x04"
        )
        self.assertEqual((len(values), size), (2, 3))

    def testDebugPrintMetadataAttribute(self):
        """Tests the _DebugPrintMetadataAttribute function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = spotlight_storedb.SpotlightStoreDatabaseFile(
            debug=True, output_writer=output_writer
        )
        metadata_attribute = spotlight_storedb.SpotlightStoreMetadataAttribute()
        metadata_attribute.property_type = 2
        metadata_attribute.value = [5, 6]
        metadata_attribute.value_type = 0x07

        test_file._DebugPrintMetadataAttribute(metadata_attribute)

        metadata_attribute.property_type = 1
        metadata_attribute.value = "text"
        metadata_attribute.value_type = 0x0F
        test_file._DebugPrintMetadataAttribute(metadata_attribute)

        output = "".join(output_writer.output)
        self.assertRegex(output, "Integer: 1\t+: 6\n")
        self.assertRegex(output, "Value\t+: text\n")

    def testDebugPrintTimeValues(self):
        """Tests the Cocoa and POSIX time debug print functions."""
        output_writer = test_lib.TestOutputWriter()
        test_file = spotlight_storedb.SpotlightStoreDatabaseFile(
            debug=True, output_writer=output_writer
        )

        test_file._DebugPrintCocoaTimeValue("Time", 0)
        test_file._DebugPrintPosixTimeValue("Time", 0)
        self.assertEqual(
            output_writer.output, ["Time\t\t\t\t\t\t\t\t\t: Not set (0)\n"] * 2
        )

    def testDecompressLZ4PageDataWithLinkedBlocks(self):
        """Tests an LZ4 block that refers to data of the previous block."""
        test_file = spotlight_storedb.SpotlightStoreDatabaseFile()
        data = bytes(range(64))
        blocks = []
        for dictionary in (b"", data):
            compressed_data = lz4.block.compress(
                data, dict=dictionary, store_size=False
            )
            header = struct.pack("<4sII", b"bv41", len(data), len(compressed_data))
            blocks.append(header + compressed_data)

        uncompressed_data = test_file._DecompressLZ4PageData(
            b"".join(blocks) + b"bv4$", 0
        )

        self.assertEqual(uncompressed_data, data + data)

    def testReadRecordPageValuesWithOtherIdentifiers(self):
        """Tests the descriptions of record and parent identifiers."""
        output_writer = test_lib.TestOutputWriter()
        test_file = spotlight_storedb.SpotlightStoreDatabaseFile(
            debug=True, output_writer=output_writer
        )
        # Identifier 1 with parent identifier 7.
        record = struct.pack("<I5B", 5, 1, 0, 3, 7, 5)

        test_file._ReadRecordPageValues(record, 4096)

        output = "".join(output_writer.output)
        self.assertRegex(output, "\nIdentifier\t+: 1\n")
        self.assertRegex(output, "Parent file system identifier\t+: 7\n")
        self.assertEqual(test_file.number_of_metadata_items, 1)

    def testReadMetadataAttributeReferenceValueWithLocalizedString(self):
        """Tests a localized string that contains a suffix."""
        test_file = spotlight_storedb.SpotlightStoreDatabaseFile()
        index_value = spotlight_storedb.SpotlightStoreIndexValue()
        index_value.values_list = ["name\x16\x02en"]
        test_file._metadata_localized_strings = {1: index_value}

        value, bytes_read = test_file._ReadMetadataAttributeReferenceValue(3, b"\x01")

        self.assertEqual((value, bytes_read), ("name", 1))

    def testDebugPrintPosixTimeValueOutOfBounds(self):
        """Tests the _DebugPrintPosixTimeValue function out of bounds."""
        output_writer = test_lib.TestOutputWriter()
        test_file = spotlight_storedb.SpotlightStoreDatabaseFile(
            debug=True, output_writer=output_writer
        )

        test_file._DebugPrintPosixTimeValue("Time", -(1 << 63))

        self.assertRegex(output_writer.output[0], "0x-?8000000000000000\n")


class SpotlightStreamsMapTest(test_lib.BaseTestCase):
    """Apple Spotlight database streams map tests."""

    # pylint: disable=protected-access

    def _WriteStreamsMap(self, path, number, stream_values):
        """Writes the header, offsets and data files of a streams map.

        Args:
          path (str): path of the directory.
          number (int): number of the streams map.
          stream_values (list[bytes]): stream values that follow the first value.
        """
        offsets = []
        data = b"\x00"
        for stream_value in stream_values:
            offsets.append(len(data))
            data += stream_value

        # The first stream value is the padding byte at offset 0.
        offsets.insert(0, 0)
        header = struct.pack(
            "<8s12I",
            b"\x00PataD\x00\x00",
            0,
            0,
            0,
            len(data),
            0,
            len(offsets),
            *([0] * 6),
        )
        for suffix, file_data in (
            ("header", header),
            ("offsets", struct.pack(f"<{len(offsets):d}I", *offsets)),
            ("data", data),
        ):
            filename = f"dbStr-{number:d}.map.{suffix:s}"
            with open(os.path.join(path, filename), "wb") as file_object:
                file_object.write(file_data)

    def testReadFileObjectWithStreamsMaps(self):
        """Tests reading a store database file that uses streams maps."""
        records_data = _CreateRecord(2, _ATTRIBUTES_DATA)
        data = _CreateStoreFile(
            _CreateRecordPage(records_data), block_numbers=(0, 0, 0, 0, 0)
        )

        def CreateValue(value_data):
            """Creates a stream value.

            Args:
              value_data (bytes): value data.

            Returns:
              bytes: stream value, that starts with the size of the value data.
            """
            return bytes([len(value_data)]) + value_data

        metadata_types = [
            CreateValue(b"\x00\x00flag\x00"),
            CreateValue(b"\x0f\x00value\x00"),
            CreateValue(b"\x0f\x02list\x00"),
            CreateValue(b"\x0f\x03localized\x00"),
            CreateValue(b"\x0b\x00name\x00"),
            # A value of which the size does not match is ignored.
            b"\x09\x00",
        ]
        metadata_values = [CreateValue(b"first\x00"), CreateValue(b"second\x00")]
        # Unknown1, index size, padding and index values.
        metadata_lists = [struct.pack("<BB2I", 0, 8, 1, 2)]
        localized_strings = [struct.pack("<BBxI", 0, 5, 2)]

        output_writer = test_lib.TestOutputWriter()
        test_file = spotlight_storedb.SpotlightStoreDatabaseFile(
            debug=True,
            file_system_helper=test_lib.TestFileSystemHelper(),
            output_writer=output_writer,
        )
        with tempfile.TemporaryDirectory() as temp_directory:
            for number, stream_values in enumerate(
                (
                    metadata_types,
                    metadata_values,
                    [],
                    metadata_lists,
                    localized_strings,
                ),
                start=1,
            ):
                self._WriteStreamsMap(temp_directory, number, stream_values)

            path = os.path.join(temp_directory, "store.db")
            with open(path, "wb") as file_object:
                file_object.write(data)

            test_file.Open(path)
            metadata_item = test_file.GetMetadataItemByIdentifier(2)
            test_file.Close()

        values = {
            key: attribute.value for key, attribute in metadata_item.attributes.items()
        }
        self.assertEqual(values["list"], ["first", "second"])
        self.assertEqual(values["localized"], "second")
        self.assertEqual(len(test_file._metadata_types), 5)
        self.assertIn("Stream value: 1 data", "".join(output_writer.output))

    def testReadStreamsMapFiles(self):
        """Tests reading the streams map files with debug output."""
        output_writer = test_lib.TestOutputWriter()
        with tempfile.TemporaryDirectory() as temp_directory:
            self._WriteStreamsMap(temp_directory, 1, [b"ab", b"cde"])
            for suffix in ("header", "offsets", "data"):
                path = os.path.join(temp_directory, f"dbStr-1.map.{suffix:s}")
                with open(path, "ab") as file_object:
                    file_object.write(b"TAIL")

            header_file = spotlight_storedb.SpotlightStreamsMapHeaderFile(
                debug=True, output_writer=output_writer
            )
            header_file.Open(os.path.join(temp_directory, "dbStr-1.map.header"))
            header_file.Close()

            offsets_file = spotlight_storedb.SpotlightStreamsMapOffsetsFile(
                header_file.data_size,
                header_file.number_of_offsets,
                debug=True,
                output_writer=output_writer,
            )
            offsets_file.Open(os.path.join(temp_directory, "dbStr-1.map.offsets"))
            offsets_file.Close()

            data_file = spotlight_storedb.SpotlightStreamsMapDataFile(
                header_file.data_size,
                offsets_file.ranges,
                debug=True,
                output_writer=output_writer,
            )
            data_file.Open(os.path.join(temp_directory, "dbStr-1.map.data"))
            data_file.Close()

        self.assertEqual(header_file.data_size, 6)
        self.assertEqual(header_file.number_of_offsets, 3)
        self.assertEqual(offsets_file.ranges, [(0, 1), (1, 2), (3, 3)])
        self.assertEqual(data_file.stream_values, [b"\x00", b"ab", b"cde"])

        output = "".join(output_writer.output)
        self.assertEqual(output.count("Trailing data"), 3)
        self.assertRegex(output, "Range: 2\t+: 0x00000003 - 0x00000006 \\(3\\)")

    def testVariableSizeIntegerOfDataFile(self):
        """Tests the _ReadVariableSizeInteger function of the data file."""
        test_file = spotlight_storedb.SpotlightStreamsMapDataFile(0, [])

        for data, expected_result in (
            (b"\x24", (36, 1)),
            (b"\x81\x02", (0x0102, 2)),
            (b"\xf8\x00\x00\x00\x00\x24", (36, 6)),
        ):
            self.assertEqual(test_file._ReadVariableSizeInteger(data), expected_result)

    def testReadWithMappingErrors(self):
        """Tests the streams map read functions with mapping errors."""

        class TestOffsetsFile(
            data_format_test.ErrorDataTypeMapMixin,
            spotlight_storedb.SpotlightStreamsMapOffsetsFile,
        ):
            """Offsets file where the offsets cannot be mapped."""

            _error_data_type_maps = ("array_of_uint32le",)

        with self.assertRaisesRegex(errors.ParseError, "32-bit offsets"):
            TestOffsetsFile(0, 1).ReadFileObject(io.BytesIO(bytes(4)))

        class TestStoreDatabaseFile(
            data_format_test.ErrorDataTypeMapMixin,
            spotlight_storedb.SpotlightStoreDatabaseFile,
        ):
            """Store database file with stream values that cannot be mapped."""

            _error_data_type_maps = (
                "spotlight_metadata_attribute_type",
                "spotlight_store_db_index_values",
            )

            def __init__(self, stream_value):
                """Initializes a store database file for testing.

                Args:
                  stream_value (bytes): data of stream value 1.
                """
                super().__init__()
                self._stream_value = stream_value

            def _ReadStreamsMap(self, streams_map_number):
                """Reads a streams map.

                Args:
                  streams_map_number (int): number of the streams map.

                Returns:
                  list[bytes]: stream values.
                """
                return [b"", self._stream_value]

        test_file = TestStoreDatabaseFile(b"\x01\x04\x00\x00\x00\x00")
        with self.assertRaisesRegex(errors.ParseError, "stream value: 1"):
            test_file._ReadIndexStreamsMap(3, {})

        # The first byte contains the size of the stream value data.
        test_file = TestStoreDatabaseFile(b"\x01a")
        with self.assertRaisesRegex(errors.ParseError, "stream value: 1"):
            test_file._ReadMetadataAttributeStreamsMap(1, {})


if __name__ == "__main__":
    unittest.main()
