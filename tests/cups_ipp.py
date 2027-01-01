"""Tests for CUPS Internet Printing Protocol (IPP) files."""

import io
import struct
import unittest

from dtformats import cups_ipp
from dtformats import errors

from tests import test_lib


class CupsIppFileTest(test_lib.BaseTestCase):
    """CUPS Internet Printing Protocol (IPP) file tests."""

    # pylint: disable=protected-access

    _DATE_TIME_VALUE_DATA = bytes(
        bytearray([0x07, 0xE6, 0x07, 0x07, 0x00, 0x12, 0x1A, 0x00, 0x2B, 0x00, 0x00])
    )

    # TODO: test _FormatIntegerAsTagValue function

    # TODO: test _ReadAttribute function
    # TODO: test _ReadAttributesGroup function
    # TODO: test _ReadBooleanValue function

    def testReadDateTimeValue(self):
        """Tests the _ReadDateTimeValue function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = cups_ipp.CupsIppFile(output_writer=output_writer)

        date_time = test_file._ReadDateTimeValue(self._DATE_TIME_VALUE_DATA, 0)

        self.assertIsNotNone(date_time)
        iso8601_string = date_time.CopyToDateTimeStringISO8601()

        self.assertEqual(iso8601_string, "2022-07-07T00:18:26.0+00:00")

    # TODO: test _ReadIntegerValue function

    def testReadHeader(self):
        """Tests the _ReadHeader function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = cups_ipp.CupsIppFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["cups_ipp_2.0"])
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            test_file._ReadHeader(file_object)

    def testReadFileObject(self):
        """Tests the ReadFileObject function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = cups_ipp.CupsIppFile(debug=True, output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["cups_ipp_2.0"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)

    def testReadAttribute(self):
        """Tests the _ReadAttribute function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = cups_ipp.CupsIppFile(debug=True, output_writer=output_writer)

        # A date-time and a resolution attribute named "a".
        data = struct.pack(">BH1sH", 0x31, 1, b"a", 11) + self._DATE_TIME_VALUE_DATA
        test_file._ReadAttribute(io.BytesIO(data))

        output = "".join(output_writer.output)
        self.assertIn(": 2022-07-07 00:18:26.0\n", output)

        output_writer.output = []
        data = struct.pack(">BH1sH9s", 0x32, 1, b"a", 9, bytes(9))
        file_object = io.BytesIO(data)
        test_file._ReadAttribute(file_object)

        self.assertEqual(file_object.tell(), len(data))
        self.assertNotIn("Value\t", "".join(output_writer.output))

    def testReadAttributesGroup(self):
        """Tests the _ReadAttributesGroup function."""
        test_file = cups_ipp.CupsIppFile()

        with self.assertRaisesRegex(errors.ParseError, "tag value: 0x0f"):
            test_file._ReadAttributesGroup(io.BytesIO(b"\x0f"))

    def testReadBooleanValue(self):
        """Tests the _ReadBooleanValue function."""
        test_file = cups_ipp.CupsIppFile()

        self.assertFalse(test_file._ReadBooleanValue(b"\x00"))
        self.assertTrue(test_file._ReadBooleanValue(b"\x01"))

        with self.assertRaisesRegex(errors.ParseError, "boolean value"):
            test_file._ReadBooleanValue(b"\x02")

    def testReadValuesWithCutData(self):
        """Tests the date-time and integer value functions with cut data."""
        test_file = cups_ipp.CupsIppFile()

        with self.assertRaisesRegex(errors.ParseError, "date-time value"):
            test_file._ReadDateTimeValue(self._DATE_TIME_VALUE_DATA[:5], 0)

        with self.assertRaisesRegex(errors.ParseError, "integer value"):
            test_file._ReadIntegerValue(b"\x00\x01", 0)


if __name__ == "__main__":
    unittest.main()
