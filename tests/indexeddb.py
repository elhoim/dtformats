"""Tests for IndexedDB database files."""

import os
import struct
import tempfile
import unittest

from dtformats import indexeddb

from tests import test_lib


class IndexedDBDatabaseEntryTest(test_lib.BaseTestCase):
    """IndexedDB entry tests."""

    def testInitialize(self):
        """Tests the __init__ function."""
        entry = indexeddb.IndexedDBDatabaseEntry(["1"], 2, 3, b"value")

        self.assertEqual(entry.key_segments, ["1"])
        self.assertEqual(entry.sequence_number, 2)
        self.assertEqual(entry.value_type, 3)
        self.assertEqual(entry.value, b"value")


class IndexedDBDatabaseTableFileTest(test_lib.BaseTestCase):
    """IndexedDB database sorted tables (.ldb) file tests."""

    # pylint: disable=protected-access

    def testReadKeyPrefix(self):
        """Tests the _ReadKeyPrefix function."""
        test_file = indexeddb.IndexedDBDatabaseTableFile()

        key_prefix, bytes_read = test_file._ReadKeyPrefix(b"\x00\x01\x02\x03rest")
        self.assertEqual(key_prefix, (1, 2, 3))
        self.assertEqual(bytes_read, 4)

        # Sizes of 2 bytes for each of the identifiers.
        key_prefix, bytes_read = test_file._ReadKeyPrefix(
            b"\x25\x01\x02\x03\x04\x05\x06"
        )
        self.assertEqual(key_prefix, (0x0201, 0x0403, 0x0605))
        self.assertEqual(bytes_read, 7)

    def testReadEntries(self):
        """Tests the ReadEntries function."""
        # Each key is followed by a suffix of the value type and sequence number.
        data_block = test_lib.CreateLevelDBTableBlock(
            [
                (0, b"\x00\x00\x00\x00\x05" + struct.pack("<Q", 10 << 8 | 1), b"a"),
                (0, b"\x00\x01\x02\x03ab" + struct.pack("<Q", 11 << 8), b"b"),
                (0, b"\x00\x01\x02\x03" + struct.pack("<Q", 12 << 8 | 1), b"c"),
            ]
        )
        test_file = indexeddb.IndexedDBDatabaseTableFile()

        with tempfile.TemporaryDirectory() as temp_directory:
            path = os.path.join(temp_directory, "000005.ldb")
            with open(path, "wb") as file_object:
                file_object.write(test_lib.CreateLevelDBTableFile(data_block))

            test_file.Open(path)
            entries = list(test_file.ReadEntries())
            test_file.Close()

        self.assertEqual(
            [entry.key_segments for entry in entries],
            [["0", "0", "0", "5"], ["1", "2", "3", "'ab'"], ["1", "2", "3"]],
        )
        self.assertEqual([entry.sequence_number for entry in entries], [10, 11, 12])
        self.assertEqual([entry.value_type for entry in entries], [1, 0, 1])
        self.assertEqual([entry.value for entry in entries], [b"a", b"b", b"c"])


if __name__ == "__main__":
    unittest.main()
