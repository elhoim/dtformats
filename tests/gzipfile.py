"""Tests for GZip files."""

# Note: do not rename file to gzip.py this can cause the exception:
# AttributeError: 'module' object has no attribute 'GzipFile'
# when using pip.

import io
import struct
import unittest
import zlib

from dtformats import errors
from dtformats import gzipfile

from tests import test_lib


class GZipFileTest(test_lib.BaseTestCase):
    """GZip file tests."""

    # pylint: disable=protected-access

    # TODO: test _ReadCompressedData function
    # TODO: test _ReadMemberCompressedData function
    # TODO: test _ReadMemberFooter function

    def testReadMemberHeader(self):
        """Tests the _ReadMemberHeader function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = gzipfile.GZipFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["syslog.gz"])
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            test_file._ReadMemberHeader(file_object)

    def testReadFileObject(self):
        """Tests the ReadFileObject."""
        output_writer = test_lib.TestOutputWriter()
        # TODO: add debug=True
        test_file = gzipfile.GZipFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["syslog.gz"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)

    def testReadFileObjectWithOptionalHeaderFields(self):
        """Tests the ReadFileObject function with optional header fields."""
        compressor = zlib.compressobj(wbits=-zlib.MAX_WBITS)
        compressed_data = compressor.compress(b"test data") + compressor.flush()

        # Flags: header CRC, extra field, filename and comment.
        member = b"".join(
            [
                struct.pack("<HBBiBB", 0x8B1F, 8, 0x1E, 0, 0, 3),
                struct.pack("<H", 4),
                b"XTRA",
                b"file.txt\x00",
                b"a comment\x00",
                b"\x12\x34",
                compressed_data,
                struct.pack("<II", zlib.crc32(b"test data"), 9),
            ]
        )
        output_writer = test_lib.TestOutputWriter()
        test_file = gzipfile.GZipFile(debug=True, output_writer=output_writer)
        test_file._file_size = len(member) * 2

        file_object = io.BytesIO(member * 2)
        test_file.ReadFileObject(file_object)

        output = "".join(output_writer.output)
        self.assertEqual(output.count(": file.txt\n"), 2)
        self.assertEqual(output.count(": a comment\n"), 2)
        self.assertEqual(file_object.tell(), len(member) * 2)

    def testReadMemberHeaderWithUnsupportedValues(self):
        """Tests the _ReadMemberHeader function with unsupported values."""
        test_file = gzipfile.GZipFile()

        data = struct.pack("<HBBiBB", 0x1234, 8, 0, 0, 0, 3)
        with self.assertRaisesRegex(errors.ParseError, "signature: 0x1234"):
            test_file._ReadMemberHeader(io.BytesIO(data))

        data = struct.pack("<HBBiBB", 0x8B1F, 7, 0, 0, 0, 3)
        with self.assertRaisesRegex(errors.ParseError, "compression method: 7"):
            test_file._ReadMemberHeader(io.BytesIO(data))


if __name__ == "__main__":
    unittest.main()
