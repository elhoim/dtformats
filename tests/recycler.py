"""Tests for Windows Recycler INFO2 files."""

import io
import struct
import unittest

from dtformats import errors
from dtformats import recycler

from tests import test_lib


class RecyclerInfo2FileTest(test_lib.BaseTestCase):
    """Windows Recycler INFO2 file tests."""

    # pylint: disable=protected-access

    # TODO: add test for _FormatANSIString
    # TODO: add test for _ReadFileEntry

    def testReadFileHeader(self):
        """Tests the _ReadFileHeader function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = recycler.RecyclerInfo2File(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["INFO2"])
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            test_file._ReadFileHeader(file_object)

    def testReadFileObjectFormatVersion1(self):
        """Tests the ReadFileObject function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = recycler.RecyclerInfo2File(debug=True, output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["INFO2"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)

    def testFormatANSIString(self):
        """Tests the _FormatANSIString function."""
        test_file = recycler.RecyclerInfo2File()

        self.assertEqual(test_file._FormatANSIString(b"\x80"), "\u20ac")

        with self.assertRaisesRegex(errors.ParseError, "decode ANSI string"):
            test_file._FormatANSIString(b"\x81")

    def testReadFileEntryWithCutData(self):
        """Tests the _ReadFileEntry function with cut data."""
        test_file = recycler.RecyclerInfo2File()

        test_file._file_entry_data_size = 100
        with self.assertRaisesRegex(errors.ParseError, "file entry data"):
            test_file._ReadFileEntry(io.BytesIO(bytes(100)))

        # The Unicode original filename that follows the first 280 bytes is cut.
        test_file._file_entry_data_size = 282
        with self.assertRaisesRegex(errors.ParseError, "0x00000118"):
            test_file._ReadFileEntry(io.BytesIO(bytes(280) + b"a\x00"))

    def testReadFileHeaderWithUnsupportedEntrySize(self):
        """Tests the _ReadFileHeader function with an unsupported entry size."""
        test_file = recycler.RecyclerInfo2File()

        data = struct.pack("<IIIII", 5, 0, 0, 281, 0)
        with self.assertRaisesRegex(errors.ParseError, "file entry size: 281"):
            test_file._ReadFileHeader(io.BytesIO(data))


if __name__ == "__main__":
    unittest.main()
