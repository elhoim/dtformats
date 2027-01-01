"""Tests for Mac OS com.apple.loginitems.plist Alias value data."""

import io
import struct
import unittest

from dtformats import alias_data
from dtformats import errors

from tests import test_lib


class MacOSLoginItemAliasDataTest(test_lib.BaseTestCase):
    """Mac OS com.apple.loginitems.plist Alias value data tests."""

    # pylint: disable=protected-access

    # TODO: add test for _FormatIntegerAsHFSTime64bit
    # TODO: add test for _ReadRecordHeader
    # TODO: add test for _ReadRecordV3
    # TODO: add test for _ReadTaggedValue

    def testReadFileObject(self):
        """Tests the ReadFileObject."""
        output_writer = test_lib.TestOutputWriter()
        test_file = alias_data.MacOSLoginItemAliasData(
            debug=True, output_writer=output_writer
        )

        test_file_path = self._GetTestFilePath(
            ["com.apple.loginitems.plist.alias_data"]
        )
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)

    def testFormatIntegerAsHFSTime64bit(self):
        """Tests the _FormatIntegerAsHFSTime64bit function."""
        test_file = alias_data.MacOSLoginItemAliasData()

        formatted_time = test_file._FormatIntegerAsHFSTime64bit(0)
        self.assertEqual(formatted_time, "Not set (0)")

        formatted_time = test_file._FormatIntegerAsHFSTime64bit(65536 + 5)
        self.assertEqual(formatted_time, "1904-01-01 00:00:01.005 UTC")

        formatted_time = test_file._FormatIntegerAsHFSTime64bit(1 << 56)
        self.assertEqual(formatted_time, "0x100000000000000")

    def testReadRecordHeader(self):
        """Tests the _ReadRecordHeader function."""
        test_file = alias_data.MacOSLoginItemAliasData()

        file_object = io.BytesIO(struct.pack(">4sHH", b"ABCD", 8, 2))
        with self.assertRaisesRegex(errors.ParseError, "application information"):
            test_file._ReadRecordHeader(file_object, 0)

    def testReadFileObjectWithRecordVersion2(self):
        """Tests the ReadFileObject function with a version 2 record."""
        output_writer = test_lib.TestOutputWriter()
        test_file = alias_data.MacOSLoginItemAliasData(
            debug=True, output_writer=output_writer
        )

        # A version 2 record is 142 bytes and follows the 8 bytes header.
        record = struct.pack(
            ">H28sI2s2sI64sII",
            1,
            b"\x06Volume",
            0,
            b"H+",
            b"\x00\x05",
            7,
            b"\x04file",
            8,
            0,
        ).ljust(142, b"\x00")
        data = struct.pack(">4sHH", bytes(4), 150, 2) + record
        test_file._file_size = len(data)

        file_object = io.BytesIO(data)
        test_file.ReadFileObject(file_object)

        output = "".join(output_writer.output)
        self.assertIn("record data", output)
        self.assertNotIn("tagged value", output)
        # The definition of a version 2 record does not include the last 28 bytes.
        self.assertEqual(file_object.tell(), 8 + 114)

        test_file._file_size = len(data) + 1
        with self.assertRaisesRegex(errors.ParseError, "record size"):
            test_file.ReadFileObject(io.BytesIO(data))


if __name__ == "__main__":
    unittest.main()
