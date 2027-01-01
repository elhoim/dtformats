"""Tests for Windows Jump List files:
* .automaticDestinations-ms
* .customDestinations-ms
"""

import io
import struct
import unittest

import pyolecf

from dtformats import errors
from dtformats import jump_list

from tests import data_format as data_format_test
from tests import test_lib


class JumpListEntryTest(test_lib.BaseTestCase):
    """Jump list entry tests."""

    def testOpenClose(self):
        """Tests the Open and Close functions."""
        lnk_file_entry = jump_list.JumpListEntry("test")

        # TODO: implement.
        _ = lnk_file_entry

    # TODO: add tests for GetShellItems


class AutomaticDestinationsFileTest(test_lib.BaseTestCase):
    """Automatic Destinations Jump List file tests."""

    # pylint: disable=protected-access

    # TODO: add tests for _FormatIntegerAsPathSize.
    # TODO: add tests for _FormatString.

    def testReadDestList(self):
        """Tests the _ReadDestList function."""
        test_file_path = self._GetTestFilePath(
            ["1b4dd67f29cb1962.automaticDestinations-ms"]
        )
        self._SkipIfPathNotExists(test_file_path)

        output_writer = test_lib.TestOutputWriter()
        test_file = jump_list.AutomaticDestinationsFile(output_writer=output_writer)

        with open(test_file_path, "rb") as file_object:
            olecf_file = pyolecf.file()
            olecf_file.open_file_object(file_object)

            try:
                test_file._ReadDestList(olecf_file.root_item)

            finally:
                olecf_file.close()

    # TODO: add tests for _ReadDestListEntry.
    # TODO: add tests for _ReadDestListHeader.

    def testGetJumpListEntriesOnV1File(self):
        """Tests the GetJumpListEntries function on a format version 1 file."""
        test_file_path = self._GetTestFilePath(
            ["1b4dd67f29cb1962.automaticDestinations-ms"]
        )
        self._SkipIfPathNotExists(test_file_path)

        output_writer = test_lib.TestOutputWriter()
        test_file = jump_list.AutomaticDestinationsFile(output_writer=output_writer)
        test_file.Open(test_file_path)

        try:
            jump_list_entries = list(test_file.GetJumpListEntries())
        finally:
            test_file.Close()

        self.assertEqual(len(jump_list_entries), 7)

    def testGetJumpListEntriesOnV3File(self):
        """Tests the GetJumpListEntries function on a format version 3 file."""
        test_file_path = self._GetTestFilePath(
            ["9d1f905ce5044aee.automaticDestinations-ms"]
        )
        self._SkipIfPathNotExists(test_file_path)

        output_writer = test_lib.TestOutputWriter()
        test_file = jump_list.AutomaticDestinationsFile(output_writer=output_writer)
        test_file.Open(test_file_path)

        try:
            jump_list_entries = list(test_file.GetJumpListEntries())
        finally:
            test_file.Close()

        self.assertEqual(len(jump_list_entries), 2)


class CustomDestinationsFileTest(test_lib.BaseTestCase):
    """Custom Destinations Jump List file tests."""

    # pylint: disable=protected-access

    # TODO: add tests for _DebugPrintFileFooter.
    # TODO: add tests for _DebugPrintFileHeader.
    # TODO: add tests for _ReadFileFooter.
    # TODO: add tests for _ReadFileHeader.

    def testGetJumpListEntries(self):
        """Tests the GetJumpListEntries function."""
        # typos:disable
        test_file_path = self._GetTestFilePath(
            ["5afe4de1b92fc382.customDestinations-ms"]
        )
        # typos:enable
        self._SkipIfPathNotExists(test_file_path)

        output_writer = test_lib.TestOutputWriter()
        test_file = jump_list.CustomDestinationsFile(output_writer=output_writer)
        test_file.Open(test_file_path)

        try:
            jump_list_entries = list(test_file.GetJumpListEntries())
        finally:
            test_file.Close()

        self.assertEqual(len(jump_list_entries), 9)


# The class identifier of a Windows Shortcut (LNK) file.
_LNK_CLASS_IDENTIFIER = (
    b"\x01\x14\x02\x00\x00\x00\x00\x00\xc0\x00\x00\x00\x00\x00\x00\x46"
)


def _CreateLNKData():
    """Creates the data of a minimal Windows Shortcut (LNK) file.

    Returns:
      bytes: LNK file data.
    """
    header = struct.pack(
        "<I16sII24sIIIHHII",
        0x4C,
        _LNK_CLASS_IDENTIFIER,
        0,
        0x20,
        b"",
        0,
        0,
        1,
        0,
        0,
        0,
        0,
    )
    # A terminal block ends the extra data.
    return header + bytes(4)


class TestOLECFItem(io.BytesIO):
    """OLECF item for testing.

    Attributes:
      name (str): name of the item.
      size (int): size of the item.
      sub_items (list[TestOLECFItem]): sub items.
    """

    def __init__(self, name, data=b"", sub_items=None):
        """Initializes an OLECF item for testing.

        Args:
          name (str): name of the item.
          data (Optional[bytes]): data of the item.
          sub_items (Optional[list[TestOLECFItem]]): sub items.
        """
        super().__init__(data)
        self.name = name
        self.size = len(data)
        self.sub_items = sub_items or []

    # The following methods are part of the pyolecf item interface.
    # pylint: disable=invalid-name

    def get_offset(self):
        """Retrieves the current offset.

        Returns:
          int: current offset.
        """
        return self.tell()

    def get_size(self):
        """Retrieves the size.

        Returns:
          int: size of the item.
        """
        return self.size

    def get_sub_item_by_name(self, name):
        """Retrieves a sub item by name.

        Args:
          name (str): name of the sub item.

        Returns:
          TestOLECFItem: sub item or None if not available.
        """
        for sub_item in self.sub_items:
            if sub_item.name == name:
                return sub_item

        return None


class AutomaticDestinationsDestListTest(test_lib.BaseTestCase):
    """Automatic Destinations Jump List DestList stream tests."""

    # pylint: disable=protected-access

    def _CreateDestList(self, format_version):
        """Creates DestList stream data with a single entry.

        Args:
          format_version (int): format version.

        Returns:
          bytes: DestList stream data.
        """
        header = struct.pack("<IIIfIIII", format_version, 1, 0, 0.0, 1, 0, 1, 0)

        path = "C:\\file".encode("utf-16-le")
        entry = struct.pack("<Q64s16sIIfQi", 0, b"", b"host", 1, 0, 0.0, 0, -1)
        if format_version == 1:
            entry += struct.pack("<H", len(path) // 2) + path
        else:
            entry += struct.pack("<iIQH", 0, 0, 0, len(path) // 2) + path
            entry += bytes(4)

        return header + entry

    def testFormatIntegerAsPathSize(self):
        """Tests the _FormatIntegerAsPathSize function."""
        test_file = jump_list.AutomaticDestinationsFile()

        formatted_path_size = test_file._FormatIntegerAsPathSize(3)
        self.assertEqual(formatted_path_size, "3 characters (6 bytes)")

    def testReadDestList(self):
        """Tests the _ReadDestList function."""
        for format_version in (1, 3):
            output_writer = test_lib.TestOutputWriter()
            test_file = jump_list.AutomaticDestinationsFile(
                debug=True, output_writer=output_writer
            )
            dest_list = TestOLECFItem(
                "DestList", data=self._CreateDestList(format_version)
            )

            test_file._ReadDestList(TestOLECFItem("root", sub_items=[dest_list]))

            self.assertEqual(test_file._format_version, format_version)
            self.assertEqual(dest_list.tell(), dest_list.size)

            output = "".join(output_writer.output)
            self.assertIn("7 characters (14 bytes)", output)
            self.assertIn("C:\\file", output)

    def testReadDestListWithMissingItems(self):
        """Tests the _ReadDestList function with missing items."""
        test_file = jump_list.AutomaticDestinationsFile()

        with self.assertRaisesRegex(errors.ParseError, "root item"):
            test_file._ReadDestList(None)

        with self.assertRaisesRegex(errors.ParseError, "DestList stream"):
            test_file._ReadDestList(TestOLECFItem("root"))

    def testReadDestListHeaderWithUnsupportedVersion(self):
        """Tests the _ReadDestListHeader function with an unsupported version."""
        test_file = jump_list.AutomaticDestinationsFile()
        olecf_item = TestOLECFItem("DestList", data=self._CreateDestList(5))

        with self.assertRaisesRegex(errors.ParseError, "format version: 5"):
            test_file._ReadDestListHeader(olecf_item)

        self.assertIsNone(test_file._format_version)

    def testReadJumpListEntry(self):
        """Tests the _ReadJumpListEntry function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = jump_list.AutomaticDestinationsFile(
            debug=True, output_writer=output_writer
        )
        jump_list_entry = test_file._ReadJumpListEntry(
            TestOLECFItem("1", data=_CreateLNKData())
        )

        self.assertEqual(jump_list_entry.identifier, "1")
        self.assertIn("stream: 1", "".join(output_writer.output))

        with self.assertRaisesRegex(errors.ParseError, "from stream: 2"):
            test_file._ReadJumpListEntry(TestOLECFItem("2", data=bytes(76)))


class CustomDestinationsCategoryTest(test_lib.BaseTestCase):
    """Custom Destinations Jump List category tests."""

    # pylint: disable=protected-access

    _FOOTER = b"\xab\xfb\xbf\xba"

    def _ReadFile(self, data, output_writer=None):
        """Reads Custom Destinations file data.

        Args:
          data (bytes): file data.
          output_writer (Optional[OutputWriter]): output writer.

        Returns:
          list[JumpListEntry]: jump list entries.
        """
        test_file = jump_list.CustomDestinationsFile(
            debug=bool(output_writer), output_writer=output_writer
        )
        test_file._file_size = len(data)
        test_file.ReadFileObject(io.BytesIO(data))

        return list(test_file.GetJumpListEntries())

    def testReadFileObject(self):
        """Tests the ReadFileObject function."""
        category_name = "Name".encode("utf-16-le")
        data = b"".join(
            [
                struct.pack("<III", 2, 3, 0),
                # A custom category with a single entry.
                struct.pack("<IH", 0, 4),
                category_name,
                struct.pack("<I", 1),
                jump_list.CustomDestinationsFile._LNK_GUID,
                _CreateLNKData(),
                self._FOOTER,
                # A known category.
                struct.pack("<II", 1, 2),
                self._FOOTER,
                # User tasks with fewer entries than defined.
                struct.pack("<II", 2, 1),
                self._FOOTER,
                b"trailing",
            ]
        )
        output_writer = test_lib.TestOutputWriter()
        entries = self._ReadFile(data, output_writer=output_writer)

        self.assertEqual(len(entries), 1)

        output = "".join(output_writer.output)
        self.assertIn("0 (Custom category)", output)
        self.assertIn("1 (Known category)", output)
        self.assertIn("2 (User tasks)", output)
        self.assertRegex(output, "Number of characters\t+: 4\n")
        self.assertIn("Trailing data", output)

    def testReadFileObjectWithInvalidData(self):
        """Tests the ReadFileObject function with invalid data."""
        header = struct.pack("<IIIII", 2, 1, 0, 2, 1)

        with self.assertRaisesRegex(errors.ParseError, "Unsupported entry: 0"):
            self._ReadFile(header + bytes(16))

        with self.assertRaisesRegex(errors.ParseError, "footer signature"):
            self._ReadFile(struct.pack("<IIIII", 2, 1, 0, 2, 0) + b"abcd")

        with self.assertRaisesRegex(errors.ParseError, "LNK file at offset"):
            self._ReadFile(
                header + jump_list.CustomDestinationsFile._LNK_GUID + bytes(76)
            )

    def testReadFileObjectWithCutEntryHeader(self):
        """Tests the ReadFileObject function with a cut entry header."""
        test_file = jump_list.CustomDestinationsFile()
        data = struct.pack("<IIIII", 2, 1, 0, 2, 1) + bytes(8)
        # The file size is larger than the data that can be read.
        test_file._file_size = len(data) + 16

        with self.assertRaisesRegex(errors.ParseError, "Unable to parse entry: 0"):
            test_file.ReadFileObject(io.BytesIO(data))

    def testReadCategoryHeaderWithUnsupportedType(self):
        """Tests the _ReadCategoryHeader function with an unsupported type."""

        class TestHeaderMap(data_format_test.ErrorDataTypeMap):
            """Data type map without a restriction on the category type."""

            def GetSizeHint(self, **unused_kwargs):
                """Retrieves a hint about the size.

                Returns:
                  int: hint of the number of bytes needed.
                """
                return 4

            def MapByteStream(self, byte_stream, **unused_kwargs):
                """Maps the data type on a byte stream.

                Args:
                  byte_stream (bytes): byte stream.

                Returns:
                  TestCategoryHeader: category header.
                """
                return TestCategoryHeader()

        class TestCategoryHeader:
            """Category header of an unsupported type."""

            category_type = 3

        class TestCustomDestinationsFile(jump_list.CustomDestinationsFile):
            """Custom destinations file that maps any category type."""

            def _GetDataTypeMap(self, name):
                """Retrieves a data type map.

                Args:
                  name (str): name of the data type as defined by the format definition.

                Returns:
                  dtfabric.DataTypeMap: data type map.
                """
                return TestHeaderMap(None)

        test_file = TestCustomDestinationsFile()

        with self.assertRaisesRegex(errors.ParseError, "category type: 3"):
            test_file._ReadCategoryHeader(io.BytesIO(bytes(4)), 0)


if __name__ == "__main__":
    unittest.main()
