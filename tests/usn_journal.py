"""Tests for USN change journal records."""

import io
import struct
import unittest

from dtformats import usn_journal

from tests import test_lib


class USNRecordsTest(test_lib.BaseTestCase):
    """USN change journal records tests."""

    # pylint: disable=protected-access

    def _CreateRecord(self, name):
        """Creates a version 2 USN record.

        Args:
          name (str): name of the file.

        Returns:
          bytes: USN record data.
        """
        name_data = name.encode("utf-16-le")
        record_size = (60 + len(name_data) + 7) & ~7
        header = struct.pack(
            "<IHHQQQQIIIIHH",
            record_size,
            2,
            0,
            5,
            6,
            7,
            0,
            0x100,
            0,
            0,
            0x20,
            len(name_data),
            60,
        )
        return (header + name_data).ljust(record_size, b"\x00")

    def testReadRecords(self):
        """Tests the ReadRecords function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = usn_journal.USNRecords(debug=True, output_writer=output_writer)

        # Two records followed by an empty record header.
        data = self._CreateRecord("one.txt") + self._CreateRecord("two")
        data += bytes(64)
        test_file._file_size = len(data)
        test_file.ReadFileObject(io.BytesIO(data))

        usn_records = list(test_file.ReadRecords())

        self.assertEqual([record.name for record in usn_records], ["one.txt", "two"])
        self.assertEqual(usn_records[0].parent_file_reference, 6)
        self.assertIn("one.txt", "".join(output_writer.output))

    def testReadRecordsWithSmallTrailingData(self):
        """Tests the ReadRecords function with trailing data of a small size."""
        test_file = usn_journal.USNRecords()

        data = self._CreateRecord("one.txt") + bytes(16)
        test_file._file_size = len(data)
        test_file.ReadFileObject(io.BytesIO(data))

        usn_records = list(test_file.ReadRecords())

        self.assertEqual(len(usn_records), 1)


if __name__ == "__main__":
    unittest.main()
