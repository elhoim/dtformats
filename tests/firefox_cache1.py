"""Tests for Firefox cache version 1 files."""

import os
import struct
import tempfile
import unittest

from dtformats import errors
from dtformats import firefox_cache1

from tests import test_lib


class CacheMapFileTest(test_lib.BaseTestCase):
    """Firefox cache version 1 map file tests."""

    # pylint: disable=protected-access

    def _CreateMapFile(self, major_version=1, data_size=16):
        """Creates map file data with a single record.

        Args:
          major_version (Optional[int]): major format version.
          data_size (Optional[int]): data size stored in the header.

        Returns:
          bytes: file data.
        """
        header = struct.pack(">HHIiIi", major_version, 19, data_size, 3, 0, 4)
        header += bytes(2 * 32 * 4)
        return header + struct.pack(">IIII", 0x11223344, 2, 0x92000005, 0)

    def _ReadMapFile(self, data, output_writer=None):
        """Reads map file data from a temporary file.

        Args:
          data (bytes): file data.
          output_writer (Optional[OutputWriter]): output writer.
        """
        test_file = firefox_cache1.CacheMapFile(
            debug=bool(output_writer), output_writer=output_writer
        )
        # A file that fails to open is not closed, which blocks removal on Windows.
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp_directory:
            path = os.path.join(temp_directory, "_CACHE_MAP_")
            with open(path, "wb") as file_object:
                file_object.write(data)

            test_file.Open(path)
            test_file.Close()

    def testFormatCacheLocation(self):
        """Tests the _FormatCacheLocation function."""
        test_file = firefox_cache1.CacheMapFile()

        formatted_location = test_file._FormatCacheLocation(0x92000005)
        self.assertEqual(
            formatted_location,
            "block number: 5, extra blocks: 2, location selector: 1, "
            "reserved: 00, location flag: 1",
        )

    def testReadFileObject(self):
        """Tests the ReadFileObject function."""
        output_writer = test_lib.TestOutputWriter()
        self._ReadMapFile(self._CreateMapFile(), output_writer=output_writer)

        output = "".join(output_writer.output)
        self.assertIn("Reading record at offset: 276", output)
        self.assertRegex(output, "Hash number\t+: 287454020\n")
        self.assertIn("block number: 5, extra blocks: 2", output)

    def testReadFileObjectWithUnsupportedValues(self):
        """Tests the ReadFileObject function with unsupported header values."""
        with self.assertRaisesRegex(errors.ParseError, "format version: 2"):
            self._ReadMapFile(self._CreateMapFile(major_version=2))

        with self.assertRaisesRegex(errors.ParseError, "Data size"):
            self._ReadMapFile(self._CreateMapFile(data_size=15))


class CacheBlockFileTest(test_lib.BaseTestCase):
    """Firefox cache version 1 block file tests."""

    # pylint: disable=protected-access

    def _CreateEntry(self):
        """Creates cache entry data.

        Returns:
          bytes: cache entry data.
        """
        request = b"HTTP:http://a/\x00"
        header = struct.pack(">HHIiIIIIII", 1, 19, 5, 7, 0, 0, 0, 100, len(request), 2)
        return header + request + b"ok"

    def _ReadBlockFile(self, filename, data, output_writer=None):
        """Reads block file data from a temporary file.

        Args:
          filename (str): name of the block file.
          data (bytes): file data.
          output_writer (Optional[OutputWriter]): output writer.

        Returns:
          CacheBlockFile: cache block file.
        """
        test_file = firefox_cache1.CacheBlockFile(
            debug=bool(output_writer), output_writer=output_writer
        )
        # A file that fails to open is not closed, which blocks removal on Windows.
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp_directory:
            path = os.path.join(temp_directory, filename)
            with open(path, "wb") as file_object:
                file_object.write(data)

            test_file.Open(path)
            test_file.Close()

        return test_file

    def testFormatCacheLocation(self):
        """Tests the _FormatCacheLocation function."""
        test_file = firefox_cache1.CacheBlockFile()

        formatted_location = test_file._FormatCacheLocation(0x00000102)
        self.assertEqual(
            formatted_location,
            "block number: 258, extra blocks: 0, location selector: 0, "
            "reserved: 00, location flag: 0",
        )

    def testReadFileObject(self):
        """Tests the ReadFileObject function."""
        data = self._CreateEntry()

        for filename, block_size in (
            ("_CACHE_001_", 256),
            ("_CACHE_002_", 1024),
            ("_CACHE_003_", 4096),
        ):
            output_writer = test_lib.TestOutputWriter()
            test_file = self._ReadBlockFile(
                filename,
                data.ljust(block_size, b"\x00") + data,
                output_writer=output_writer,
            )

            self.assertEqual(test_file._block_size, block_size)

            output = "".join(output_writer.output)
            self.assertIn(f"Reading cache_entry at offset: {block_size:d} ", output)
            self.assertEqual(output.count(": HTTP:http://a/\n"), 2)

    def testReadFileObjectWithCutEntry(self):
        """Tests the ReadFileObject function with a cut cache entry."""
        output_writer = test_lib.TestOutputWriter()
        self._ReadBlockFile("_CACHE_001_", b"\x00\x01", output_writer=output_writer)

        output = "".join(output_writer.output)
        self.assertEqual(output.count("Reading cache_entry at offset"), 1)
        self.assertNotIn("Fetch count", output)

    def testReadFileObjectWithUnsupportedFilename(self):
        """Tests the ReadFileObject function with an unsupported filename."""
        with self.assertRaisesRegex(errors.ParseError, "filename: _CACHE_004_"):
            self._ReadBlockFile("_CACHE_004_", b"\x00")


if __name__ == "__main__":
    unittest.main()
