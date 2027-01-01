"""Tests for Chrome Cache files."""

import io
import os
import struct
import tempfile
import unittest

from dtformats import chrome_cache
from dtformats import errors

from tests import data_format as data_format_test
from tests import test_lib


class SuperFastHashTest(test_lib.BaseTestCase):
    """Chrome Cache super fast hash tests."""

    def testSuperFastHash(self):
        """Tests the SuperFastHash function."""
        hash_value = chrome_cache.SuperFastHash(b"")
        self.assertEqual(hash_value, 0)

        hash_value = chrome_cache.SuperFastHash(b"Some random data")
        self.assertEqual(hash_value, 1868336631)


class CacheAddressTest(test_lib.BaseTestCase):
    """Chrome Cache address tests."""

    def testInitialize(self):
        """Tests the __init__ function."""
        cache_address = chrome_cache.CacheAddress(0x00000000)
        self.assertEqual(cache_address.block_number, None)
        self.assertEqual(cache_address.block_offset, None)
        self.assertEqual(cache_address.block_size, None)
        self.assertEqual(cache_address.filename, None)
        self.assertFalse(cache_address.is_initialized)
        self.assertEqual(cache_address.value, 0x00000000)

        cache_address = chrome_cache.CacheAddress(0x80000000)
        self.assertEqual(cache_address.block_number, None)
        self.assertEqual(cache_address.block_offset, None)
        self.assertEqual(cache_address.block_size, None)
        self.assertEqual(cache_address.filename, "f_000000")
        self.assertTrue(cache_address.is_initialized)
        self.assertEqual(cache_address.value, 0x80000000)

        cache_address = chrome_cache.CacheAddress(0x10001234)
        self.assertEqual(cache_address.block_number, 4660)
        self.assertEqual(cache_address.block_offset, 0x0002AF50)
        self.assertEqual(cache_address.block_size, 0)
        self.assertEqual(cache_address.filename, "data_0")
        self.assertFalse(cache_address.is_initialized)
        self.assertEqual(cache_address.value, 0x10001234)

    def testGetDebugString(self):
        """Tests the GetDebugString function."""
        cache_address = chrome_cache.CacheAddress(0x00000000)
        debug_string = cache_address.GetDebugString()
        expected_debug_string = "0x00000000 (uninitialized)"
        self.assertEqual(debug_string, expected_debug_string)

        cache_address = chrome_cache.CacheAddress(0x80000000)
        debug_string = cache_address.GetDebugString()
        expected_debug_string = (
            "0x80000000 (initialized: True, file type: Separate file, "
            "filename: f_000000)"
        )
        self.assertEqual(debug_string, expected_debug_string)

        cache_address = chrome_cache.CacheAddress(0x10001234)
        debug_string = cache_address.GetDebugString()
        expected_debug_string = (
            "0x10001234 (initialized: False, file type: Rankings block file, "
            "filename: data_0, block number: 4660, block offset: 0x0002af50, "
            "block size: 0)"
        )
        self.assertEqual(debug_string, expected_debug_string)


class CacheEntryTest(test_lib.BaseTestCase):
    """Chrome Cache entry tests."""

    def testInitialize(self):
        """Tests the __init__ function."""
        cache_entry = chrome_cache.CacheEntry()
        self.assertIsNotNone(cache_entry)


class DataBlockFileTest(test_lib.BaseTestCase):
    """Chrome Cache data block file tests."""

    # pylint: disable=protected-access

    # TODO: add tests for _DebugPrintAllocationBitmap.
    # TODO: add tests for _DebugPrintCacheEntry.
    # TODO: add tests for _DebugPrintFileHeader.
    # TODO: add tests for _ReadFileHeader.
    # TODO: add tests for ReadCacheEntry.

    def testReadFileObject(self):
        """Tests the ReadFileObject function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = chrome_cache.DataBlockFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["chrome_cache", "data_0"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)


class IndexFileTest(test_lib.BaseTestCase):
    """Chrome Cache index file tests."""

    # pylint: disable=protected-access

    # TODO: add tests for _DebugPrintFileHeader.
    # TODO: add tests for _DebugPrintLRUData.
    # TODO: add tests for _ReadFileHeader.
    # TODO: add tests for _ReadLRUData.
    # TODO: add tests for _ReadIndexTable.

    def testReadFileObject(self):
        """Tests the ReadFileObject function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = chrome_cache.IndexFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["chrome_cache", "index"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)


class ChromeCacheParserTest(test_lib.BaseTestCase):
    """Chrome Cache parser tests."""

    # TODO: add tests for ParseDirectory.


class ChromeCacheFormatTest(test_lib.BaseTestCase):
    """Chrome Cache format tests."""

    # pylint: disable=protected-access

    def _CreateDataBlockFile(self, minor_version=1, key=b""):
        """Creates data block file data with a single cache entry.

        Args:
          minor_version (Optional[int]): minor format version.
          key (Optional[bytes]): cache entry key.

        Returns:
          bytes: file data.
        """
        header = struct.pack(
            "<IHHHHIII", 0xC104CAC3, minor_version, 2, 1, 0, 256, 1, 16
        )
        # The header is followed by 14 values and the allocation bitmap, where
        # blocks 0, 1 and 3 are allocated.
        header += bytes(14 * 4) + struct.pack("<I", 0x0000000B)
        header = header.ljust(8192, b"\x00")

        entry = struct.pack(
            "<IIIIIIQII4I4II16sI160s",
            0x01020304,
            0xA0010001,
            0x90000002,
            0,
            0,
            0,
            1000000,
            len(key),
            0,
            *(10, 0, 0, 0),
            *(0x80000001, 0, 0, 0),
            0,
            b"",
            0,
            key,
        )
        return header + entry

    def testSuperFastHashRemainders(self):
        """Tests the SuperFastHash function with the different remainders."""
        # Values determined with the C reference implementation by Paul Hsieh.
        for key, expected_hash_value in (
            (b"a", 0x115EA782),
            (b"ab", 0x516B8B44),
            (b"abc", 0xD2BE198A),
            (b"abcdefg", 0xF071C3ED),
        ):
            self.assertEqual(chrome_cache.SuperFastHash(key), expected_hash_value)
            self.assertEqual(
                chrome_cache.SuperFastHash(key.decode("ascii")), expected_hash_value
            )

    def testReadDataBlockFile(self):
        """Tests reading a data block file and a cache entry."""
        output_writer = test_lib.TestOutputWriter()

        class TestDataBlockFile(chrome_cache.DataBlockFile):
            """Data block file with debug information of a cache entry."""

            # The debug definitions file has no cache entry definition.
            _DEBUG_INFORMATION = dict(
                chrome_cache.DataBlockFile._DEBUG_INFORMATION, chrome_cache_entry=[]
            )

        test_file = TestDataBlockFile(debug=True, output_writer=output_writer)

        with tempfile.TemporaryDirectory() as temp_directory:
            path = os.path.join(temp_directory, "data_1")
            with open(path, "wb") as file_object:
                file_object.write(self._CreateDataBlockFile(key=b"http://a/"))

            test_file.Open(path)
            cache_entry = test_file.ReadCacheEntry(8192)
            test_file.Close()

        self.assertEqual(test_file.format_version, "2.1")
        self.assertEqual(test_file.block_size, 256)
        self.assertEqual(cache_entry.key, "http://a/")
        self.assertEqual(cache_entry.hash, 0x01020304)
        self.assertEqual(cache_entry.creation_time, 1000000)
        self.assertEqual(cache_entry.next.value, 0xA0010001)
        self.assertEqual(cache_entry.rankings_node.value, 0x90000002)

        output = "".join(output_writer.output)
        self.assertIn(": 0 - 2 (2)\n", output)
        self.assertRegex(output, "Data stream size: 0\t+: 10")
        self.assertIn("filename: f_000001", output)
        self.assertRegex(output, "Flags\t+: 0x00000000")
        self.assertRegex(output, "Key\t+: http://a/")

    def testFormatIntegerValues(self):
        """Tests the integer formatting functions."""
        data_block_file = chrome_cache.DataBlockFile()
        index_file = chrome_cache.IndexFile()

        formatted_value = data_block_file._FormatIntegerAsCacheAddress(0)
        self.assertEqual(formatted_value, "0x00000000 (uninitialized)")

        for test_file in (data_block_file, index_file):
            formatted_value = test_file._FormatIntegerAsTimestamp(1000000)
            self.assertEqual(formatted_value, "1601-01-01 00:00:01 (0x000f4240)")

        formatted_value = index_file._FormatIntegerAsDataStreamFilename(255)
        self.assertEqual(formatted_value, "255 (f_0000ff)")

    def testReadCacheEntryWithNonASCIIKey(self):
        """Tests the ReadCacheEntry function with a non-ASCII key."""
        test_file = chrome_cache.DataBlockFile()
        test_file._file_object = io.BytesIO(self._CreateDataBlockFile(key=b"a\xff"))

        with self.assertLogs(level="WARNING"):
            cache_entry = test_file.ReadCacheEntry(8192)

        self.assertEqual(cache_entry.key, "a\ufffd")

    def testReadDataBlockFileWithUnsupportedVersion(self):
        """Tests the _ReadFileHeader function with an unsupported version."""
        test_file = chrome_cache.DataBlockFile()

        data = self._CreateDataBlockFile(minor_version=2)
        with self.assertRaisesRegex(errors.ParseError, "version: 2.2"):
            test_file._ReadFileHeader(io.BytesIO(data))

        self.assertIsNone(test_file.block_size)

    def testReadIndexFile(self):
        """Tests reading an index file with debug output."""
        header = struct.pack(
            "<IHHIIIIIIIIQ208s", 0xC103CAC3, 1, 2, 1, 0, 0, 0, 0, 2, 0, 0, 5, b""
        )
        lru_data = struct.pack(
            "<8sI5I5I5IIII28s",
            b"",
            1,
            *range(5),
            *([0x80000002] * 5),
            *([0] * 5),
            0,
            3,
            4,
            b"",
        )
        data = header + lru_data + struct.pack("<II", 0, 0xA0010001)

        output_writer = test_lib.TestOutputWriter()
        test_file = chrome_cache.IndexFile(debug=True, output_writer=output_writer)
        test_file.ReadFileObject(io.BytesIO(data))

        self.assertEqual(test_file.format_version, "2.1")
        self.assertEqual(list(test_file.index_table), [1])
        self.assertEqual(test_file.index_table[1].filename, "data_1")

        output = "".join(output_writer.output)
        self.assertRegex(output, "Filled flag\t+: 0x00000001")
        self.assertRegex(output, "Head address: 4\t+: 0x80000002")
        self.assertRegex(output, "Operation list\t+: 0x00000004")
        self.assertRegex(output, "Cache address: 1\t+: 0xa0010001")

        data = data[:4] + struct.pack("<H", 2) + data[6:]
        with self.assertRaisesRegex(errors.ParseError, "index file version: 2.2"):
            test_file.ReadFileObject(io.BytesIO(data))

    def testReadIndexTableWithMappingError(self):
        """Tests the _ReadIndexTable function with a mapping error."""

        class TestIndexFile(
            data_format_test.ErrorDataTypeMapMixin, chrome_cache.IndexFile
        ):
            """Index file where an index table entry cannot be mapped."""

            _error_data_type_maps = ("uint32le",)

        test_file = TestIndexFile()

        with self.assertRaisesRegex(errors.ParseError, "index table entry: 0"):
            test_file._ReadIndexTable(io.BytesIO(bytes(4)))

        self.assertEqual(test_file.index_table, {})

    def testParseFile(self):
        """Tests the ParseFile function."""

        class TestChromeCacheParser(chrome_cache.ChromeCacheParser):
            """Chrome Cache parser with a signature that cannot be mapped."""

            _UINT32LE = data_format_test.ErrorDataTypeMap(None)

        output_writer = test_lib.TestOutputWriter()
        test_parser = chrome_cache.ChromeCacheParser(
            debug=True, output_writer=output_writer
        )

        with tempfile.TemporaryDirectory() as temp_directory:
            path = os.path.join(temp_directory, "file")
            with open(path, "wb") as file_object:
                file_object.write(self._CreateDataBlockFile())

            test_parser.ParseFile(path)
            self.assertIn("data block file header", "".join(output_writer.output))

            with open(path, "wb") as file_object:
                file_object.write(b"\x01\x00\x00\x00")

            with self.assertRaisesRegex(errors.ParseError, "signature: 0x00000001"):
                test_parser.ParseFile(path)

            test_parser = TestChromeCacheParser()

            with self.assertRaisesRegex(errors.ParseError, "signature with error"):
                test_parser.ParseFile(path)

    def testParseFileWithIndexFile(self):
        """Tests the ParseFile function with an index file."""
        path = self._GetTestFilePath(["chrome_cache", "index"])
        self._SkipIfPathNotExists(path)

        output_writer = test_lib.TestOutputWriter()
        test_parser = chrome_cache.ChromeCacheParser(
            debug=True, output_writer=output_writer
        )
        test_parser.ParseFile(path)

        self.assertIn("index file header", "".join(output_writer.output))


if __name__ == "__main__":
    unittest.main()
