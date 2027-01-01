"""Tests for Mac OS backgrounditems.btm bookmark data."""

import io
import struct
import unittest

from dtformats import bookmark_data
from dtformats import errors

from tests import test_lib


class MacOSBackgroundItemBookmarkDataTest(test_lib.BaseTestCase):
    """Mac OS backgrounditems.btm bookmark data tests."""

    # pylint: disable=protected-access

    # TODO: add test for _ReadHeader

    def testReadFileObject(self):
        """Tests the ReadFileObject."""
        output_writer = test_lib.TestOutputWriter()
        test_file = bookmark_data.MacOSBackgroundItemBookmarkData(
            debug=True, output_writer=output_writer
        )

        test_file_path = self._GetTestFilePath(["backgrounditems.btm.bookmark_data"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)


class MacOSBackgroundItemBookmarkDataErrorTest(test_lib.BaseTestCase):
    """MacOS backgrounditems.btm bookmark data file error tests."""

    # pylint: disable=protected-access

    def testReadFileObjectWithUnsupportedValues(self):
        """Tests the ReadFileObject function with unsupported header values."""
        test_file = bookmark_data.MacOSBackgroundItemBookmarkData()
        test_file._file_size = 52

        for size, data_area_offset, error_message in (
            (53, 48, "data size"),
            (52, 44, "data area offset"),
        ):
            data = struct.pack("<4sIII32s", b"book", size, 0, data_area_offset, b"")

            with self.assertRaisesRegex(errors.ParseError, error_message):
                test_file.ReadFileObject(io.BytesIO(data + bytes(4)))

    def testReadTableOfContentsWithNextOffset(self):
        """Tests the _ReadTableOfContents function with a next TOC offset."""
        test_file = bookmark_data.MacOSBackgroundItemBookmarkData()

        # Size, record type, level, next TOC offset and number of tagged values.
        data = struct.pack("<IiIII", 12, -2, 1, 8, 0)

        with self.assertRaisesRegex(errors.ParseError, "next TOC offset"):
            test_file._ReadTableOfContents(io.BytesIO(data), 0)


if __name__ == "__main__":
    unittest.main()
