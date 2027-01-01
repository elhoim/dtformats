"""Shared test case."""

import abc
import os
import struct
import unittest

from dtformats import file_system
from dtformats import output_writers


class BaseTestCase(unittest.TestCase):
    """The base test case."""

    _TEST_DATA_PATH = os.path.join(os.getcwd(), "test_data")

    # Show full diff results, part of TestCase so does not follow our naming
    # conventions.
    maxDiff = None

    def _GetTestFilePath(self, path_segments):
        """Retrieves the path of a test file in the test data directory.

        Args:
          path_segments (list[str]): path segments inside the test data directory.

        Returns:
          str: path of the test file.
        """
        # Note that we need to pass the individual path segments to os.path.join
        # and not a list.
        return os.path.join(self._TEST_DATA_PATH, *path_segments)

    def _SkipIfPathNotExists(self, path):
        """Skips the test if the path does not exist.

        Args:
          path (str): path of a test file.

        Raises:
          SkipTest: if the path does not exist and the test should be skipped.
        """
        if not os.path.exists(path):
            filename = os.path.basename(path)
            raise unittest.SkipTest(f"missing test file: {filename:s}")


class TestFileSystemHelper(file_system.NativeFileSystemHelper):
    """File system helper that also supports a first segment with a root or drive."""

    def JoinPath(self, path_segments):
        """Joins the path segments into a path.

        Args:
          path_segments (list[str]): path segments.

        Returns:
          str: joined path.
        """
        if os.path.isabs(path_segments[0]) or path_segments[0].endswith(":"):
            return os.path.sep.join(path_segments)

        return super().JoinPath(path_segments)


def CreateLevelDBVariableSizeInteger(integer_value):
    """Creates a LevelDB variable size integer.

    Args:
      integer_value (int): integer value.

    Returns:
      bytes: variable size integer data.
    """
    data = bytearray()
    while integer_value >= 0x80:
        data.append(0x80 | (integer_value & 0x7F))
        integer_value >>= 7

    data.append(integer_value)
    return bytes(data)


def CreateLevelDBTableBlock(entries):
    """Creates the (uncompressed) data of a LevelDB table block.

    Args:
      entries (list[tuple[int, bytes, bytes]]): shared key size, non-shared key
          data and value data per entry.

    Returns:
      bytes: table block data.
    """
    data = b""
    for shared_key_size, key_data, value_data in entries:
        data += b"".join(
            [
                CreateLevelDBVariableSizeInteger(shared_key_size),
                CreateLevelDBVariableSizeInteger(len(key_data)),
                CreateLevelDBVariableSizeInteger(len(value_data)),
                key_data,
                value_data,
            ]
        )

    # A single restart value of 0 followed by the number of restart values.
    return data + struct.pack("<II", 0, 1)


def CreateLevelDBTableFile(data_block, compression_type=0):
    """Creates a LevelDB table (.ldb) file with a single data block.

    Args:
      data_block (bytes): stored, possibly compressed, data block data.
      compression_type (Optional[int]): compression type of the data block.

    Returns:
      bytes: table file data.
    """

    def CreateBlockHandle(offset, size):
        """Creates a block handle.

        Args:
          offset (int): offset of the block.
          size (int): size of the block.

        Returns:
          bytes: block handle data.
        """
        return b"".join(
            [
                CreateLevelDBVariableSizeInteger(offset),
                CreateLevelDBVariableSizeInteger(size),
            ]
        )

    data = data_block + struct.pack("<BI", compression_type, 0)

    metaindex_block_offset = len(data)
    metaindex_block = CreateLevelDBTableBlock([])
    data += metaindex_block + struct.pack("<BI", 0, 0)

    index_block_offset = len(data)
    index_block = CreateLevelDBTableBlock(
        [(0, b"indexkey", CreateBlockHandle(0, len(data_block)))]
    )
    data += index_block + struct.pack("<BI", 0, 0)

    footer = CreateBlockHandle(
        metaindex_block_offset, len(metaindex_block)
    ) + CreateBlockHandle(index_block_offset, len(index_block))

    return data + footer.ljust(40, b"\x00") + b"\x57\xfb\x80\x8b\x24\x75\x47\xdb"


class TestOutputWriter(output_writers.OutputWriter):
    """Test output writer.

    Attributes:
      output (list[str]): output written.
    """

    def __init__(self):
        """Initializes a test output writer."""
        super().__init__()
        self.output = []

    def Close(self):
        """Closes the output writer object."""
        return

    def Open(self):
        """Opens the output writer object."""
        return

    def WriteText(self, text):
        """Writes text to the output.

        Args:
          text (str): text to write.
        """
        self.output.append(text)

    @abc.abstractmethod
    def WriteValue(self, description, value):
        """Writes a value.

        Args:
          description (str): description.
          value (str): value to write.
        """
