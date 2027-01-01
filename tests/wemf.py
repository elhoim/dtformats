"""Tests for Windows (Enhanced) Metafile Format (WMF and EMF) files."""

import io
import struct
import unittest

from dtformats import errors
from dtformats import wemf

from tests import data_format as data_format_test
from tests import test_lib


class EMFFileTest(test_lib.BaseTestCase):
    """Enhanced Metafile Format (EMF) file tests."""

    # pylint: disable=protected-access

    def testDebugPrintFileHeader(self):
        """Tests the _DebugPrintFileHeader function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wemf.EMFFile(output_writer=output_writer)

        data_type_map = test_file._GetDataTypeMap("emf_file_header")
        file_header = data_type_map.CreateStructureValues(
            description_string_offset=0,
            description_string_size=1,
            file_size=2,
            format_version=3,
            number_of_handles=4,
            number_of_records=5,
            record_size=6,
            record_type=7,
            signature=8,
            unknown1=9,
        )

        test_file._DebugPrintFileHeader(file_header)

    def testDebugPrintRecordHeader(self):
        """Tests the _DebugPrintRecordHeader function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wemf.EMFFile(output_writer=output_writer)

        data_type_map = test_file._GetDataTypeMap("emf_record_header")
        record_header = data_type_map.CreateStructureValues(
            record_size=0, record_type=1
        )

        test_file._DebugPrintRecordHeader(record_header)

    # TODO: add tests for _ReadFileHeader
    # TODO: add tests for _ReadRecord
    # TODO: add tests for _ReadRecordData

    def testReadFileObject(self):
        """Tests the ReadFileObject."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wemf.EMFFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["Memo.emf"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)


class WMFFileTest(test_lib.BaseTestCase):
    """Windows Metafile Format (WMF) file tests."""

    # pylint: disable=protected-access

    def testDebugPrintHeader(self):
        """Tests the _DebugPrintHeader function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wemf.WMFFile(output_writer=output_writer)

        data_type_map = test_file._GetDataTypeMap("wmf_header")
        file_header = data_type_map.CreateStructureValues(
            file_size_lower=0,
            file_size_upper=1,
            file_type=2,
            format_version=3,
            largest_record_size=4,
            maximum_number_of_objects=5,
            number_of_records=6,
            record_size=7,
        )

        test_file._DebugPrintHeader(file_header)

    # TODO: add tests for _DebugPrintPlaceable

    def testDebugPrintRecordHeader(self):
        """Tests the _DebugPrintRecordHeader function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wemf.WMFFile(output_writer=output_writer)

        data_type_map = test_file._GetDataTypeMap("wmf_record_header")
        record_header = data_type_map.CreateStructureValues(
            record_size=0, record_type=1
        )

        test_file._DebugPrintRecordHeader(record_header)

    # TODO: add tests for _ReadHeader
    # TODO: add tests for _ReadPlaceable
    # TODO: add tests for _ReadRecord
    # TODO: add tests for _ReadRecordData

    def testReadFileObject(self):
        """Tests the ReadFileObject."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wemf.WMFFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["grid.wmf"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)


class EMFRecordDataTest(test_lib.BaseTestCase):
    """Enhanced Metafile Format (EMF) record data tests."""

    # pylint: disable=protected-access

    def testReadRecordData(self):
        """Tests the _ReadRecordData function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wemf.EMFFile(debug=True, output_writer=output_writer)

        for record_type, value, expected_string in (
            (0x0018, 0x00FF00, ": 0xff00\n"),
            (0x0025, 0x80000000, ": 0x80000000 (WHITE_BRUSH)\n"),
            (0x0025, 5, ": 0x00000005\n"),
        ):
            output_writer.output = []
            test_file._ReadRecordData(
                io.BytesIO(struct.pack("<I", value)), record_type, 4
            )
            self.assertIn(expected_string, "".join(output_writer.output))

    def testReadRecordDataWithoutDefinition(self):
        """Tests the _ReadRecordData function with a record without definition."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wemf.EMFFile(debug=True, output_writer=output_writer)

        test_file._ReadRecordData(io.BytesIO(b"\x01\x02"), 0x0001, 2)

        self.assertEqual(len(output_writer.output), 1)
        self.assertIn("01 02", output_writer.output[0])

    def testReadRecordDataWithMappingError(self):
        """Tests the _ReadRecordData function with a mapping error."""

        class TestEMFFile(wemf.EMFFile):
            """EMF file with record data that cannot be mapped."""

            _EMF_RECORD_DATA_STRUCT_TYPES = {
                0x0018: data_format_test.ErrorDataTypeMap(None)
            }

        test_file = TestEMFFile()

        with self.assertRaisesRegex(errors.ParseError, "record data"):
            test_file._ReadRecordData(io.BytesIO(bytes(4)), 0x0018, 4)

    def testReadFileObject(self):
        """Tests the ReadFileObject function with debug output."""
        test_file = wemf.EMFFile()
        header_size = test_file._GetDataTypeMap("emf_file_header").GetSizeHint()
        header = struct.pack("<II", 1, header_size).ljust(header_size, b"\x00")
        # A select object record of the white brush stock object.
        record = struct.pack("<III", 0x0025, 12, 0x80000000)
        data = header + record

        output_writer = test_lib.TestOutputWriter()
        test_file = wemf.EMFFile(debug=True, output_writer=output_writer)
        test_file._file_size = len(data)
        file_object = io.BytesIO(data)
        test_file.ReadFileObject(file_object)

        self.assertEqual(file_object.tell(), len(data))

        output = "".join(output_writer.output)
        self.assertRegex(output, "Record size\t+: 12\n")
        self.assertIn("(WHITE_BRUSH)", output)
        self.assertIn("Record data:", output)


class WMFRecordDataTest(test_lib.BaseTestCase):
    """Windows Metafile Format (WMF) record and header tests."""

    # pylint: disable=protected-access

    def _CreateHeader(self, file_type=1, record_size=9):
        """Creates header data.

        Args:
          file_type (Optional[int]): file type.
          record_size (Optional[int]): record size.

        Returns:
          bytes: header data.
        """
        return struct.pack("<HHHHHHIH", file_type, record_size, 0x300, 0, 0, 0, 0, 0)

    def testReadRecordData(self):
        """Tests the _ReadRecordData function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wemf.WMFFile(debug=True, output_writer=output_writer)

        for record_type, data, expected_strings in (
            (0x0103, struct.pack("<H", 1), [": 0x0001 (MM_TEXT)\n"]),
            (0x0107, struct.pack("<H", 3), [": 0x0003 ("]),
            (0x0127, struct.pack("<H", 2), ["device context", ": 2\n"]),
            (0x020B, struct.pack("<HH", 3, 4), [": 3\n", ": 4\n"]),
            (
                0x0B41,
                struct.pack("<I8H", 0x00CC0020, *range(11, 19)),
                ["(SRCCOPY)", ": 11\n", ": 18\n"],
            ),
        ):
            output_writer.output = []
            test_file._ReadRecordData(io.BytesIO(data), record_type, len(data))

            output = "".join(output_writer.output)
            for expected_string in expected_strings:
                self.assertIn(expected_string, output)

    def testReadRecordDataWithoutDefinition(self):
        """Tests the _ReadRecordData function with a record without definition."""
        output_writer = test_lib.TestOutputWriter()
        test_file = wemf.WMFFile(debug=True, output_writer=output_writer)

        test_file._ReadRecordData(io.BytesIO(b"\x01\x02"), 0x0000, 2)

        self.assertEqual(len(output_writer.output), 1)
        self.assertIn("01 02", output_writer.output[0])

    def testReadRecordDataWithMappingError(self):
        """Tests the _ReadRecordData function with a mapping error."""

        class TestWMFFile(wemf.WMFFile):
            """WMF file with record data that cannot be mapped."""

            _WMF_RECORD_DATA_STRUCT_TYPES = {
                0x0103: data_format_test.ErrorDataTypeMap(None)
            }

        test_file = TestWMFFile()

        with self.assertRaisesRegex(errors.ParseError, "record data"):
            test_file._ReadRecordData(io.BytesIO(bytes(2)), 0x0103, 2)

    def testReadFileObjectWithPlaceable(self):
        """Tests the ReadFileObject function with a placeable header."""
        placeable = struct.pack(
            "<4sH8sHIH", b"\xd7\xcd\xc6\x9a", 0x12, b"", 1440, 0, 0x5678
        )
        # A set map mode record with a size of 4 16-bit values.
        record = struct.pack("<IHH", 4, 0x0103, 1)
        data = placeable + self._CreateHeader() + record

        output_writer = test_lib.TestOutputWriter()
        test_file = wemf.WMFFile(debug=True, output_writer=output_writer)
        test_file._file_size = len(data)
        test_file.ReadFileObject(io.BytesIO(data))

        output = "".join(output_writer.output)
        self.assertRegex(output, "Number of units per inch\t+: 1440\n")
        self.assertRegex(output, "Checksum\t+: 0x5678\n")
        self.assertRegex(output, "Record size\t+: 4 \\(8 bytes\\)\n")
        self.assertIn("(MM_TEXT)", output)

    def testReadHeaderWithUnsupportedValues(self):
        """Tests the _ReadHeader function with unsupported values."""
        test_file = wemf.WMFFile()

        for data, error_message in (
            (self._CreateHeader(file_type=3), "file type: 3"),
            (self._CreateHeader(record_size=8), "record size: 8"),
        ):
            with self.assertRaisesRegex(errors.ParseError, error_message):
                test_file._ReadHeader(io.BytesIO(data))

    def testReadFileObjectWithReadError(self):
        """Tests the ReadFileObject function with a read error."""
        test_file = wemf.WMFFile()

        with self.assertRaisesRegex(errors.ParseError, "file signature"):
            test_file.ReadFileObject(data_format_test.ErrorBytesIO())


if __name__ == "__main__":
    unittest.main()
