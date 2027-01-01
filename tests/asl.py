"""Tests for Apple System Log (ASL) files."""

import io
import struct
import unittest

from dtformats import asl
from dtformats import errors

from tests import test_lib


class AppleSystemLogFileTest(test_lib.BaseTestCase):
    """Apple System Log (.asl) file tests."""

    # pylint: disable=protected-access

    def testFormatRecordFlags(self):
        """Tests the _FormatRecordFlags function."""
        test_file = asl.AppleSystemLogFile()

        formatted_flags = test_file._FormatRecordFlags(1)
        self.assertEqual(formatted_flags, "0x0001")

    def testFormatString(self):
        """Tests the _FormatString function."""
        test_file = asl.AppleSystemLogFile()

        formatted_string = test_file._FormatString("string\x00")
        self.assertEqual(formatted_string, "string")

    def testReadFileHeader(self):
        """Tests the _ReadFileHeader function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = asl.AppleSystemLogFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["applesystemlog.asl"])
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            test_file._ReadFileHeader(file_object)

    # TODO: add test for _ReadRecord
    # TODO: add test for _ReadRecordExtraField
    # TODO: add test for _ReadRecordString

    def testReadFileObject(self):
        """Tests the ReadFileObject function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = asl.AppleSystemLogFile(debug=True, output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["applesystemlog.asl"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)

    def testReadRecordWithInvalidAdditionalDataSize(self):
        """Tests the _ReadRecord function with invalid additional data size."""
        test_file = asl.AppleSystemLogFile()
        record_size = test_file._GetDataTypeMap("asl_record").GetSizeHint()

        # The additional data size is: data size + 6 - record size, which here is 4.
        data = struct.pack(">HI", 0, record_size - 2).ljust(record_size, b"\x00")

        with self.assertRaisesRegex(errors.ParseError, "additional data size"):
            test_file._ReadRecord(io.BytesIO(data), 0)

    def testReadRecordExtraField(self):
        """Tests the _ReadRecordExtraField function."""
        test_file = asl.AppleSystemLogFile()

        with self.assertRaisesRegex(errors.ParseError, "offset: 0x00000010"):
            test_file._ReadRecordExtraField(b"\x00\x01", 16)

    def testReadRecordString(self):
        """Tests the _ReadRecordString function."""
        test_file = asl.AppleSystemLogFile()
        file_object = io.BytesIO(b"")

        self.assertIsNone(test_file._ReadRecordString(file_object, 0))

        # Inline string with flag 8, size 3 and the characters "abc".
        string_offset = 0x8361626300000000
        string = test_file._ReadRecordString(file_object, string_offset)
        self.assertEqual(string, "abc")

        with self.assertRaisesRegex(errors.ParseError, "string flag"):
            test_file._ReadRecordString(file_object, 0x9100000000000000)

        with self.assertRaisesRegex(errors.ParseError, "string size"):
            test_file._ReadRecordString(file_object, 0x8800000000000000)

        with self.assertRaisesRegex(errors.ParseError, "Unable to decode"):
            test_file._ReadRecordString(file_object, 0x81FF000000000000)

        with self.assertRaisesRegex(errors.ParseError, "offset: 0x00000100"):
            test_file._ReadRecordString(file_object, 0x100)


if __name__ == "__main__":
    unittest.main()
