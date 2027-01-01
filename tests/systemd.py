"""Tests for systemd journal files."""

import io
import struct
import unittest

from dtformats import errors
from dtformats import systemd

from tests import test_lib


def _CreateFileHeader(header_size=240, entry_array_offset=240):
    """Creates file header data.

    Args:
      header_size (Optional[int]): header size.
      entry_array_offset (Optional[int]): offset of the first entry array.

    Returns:
      bytes: file header data.
    """
    data = struct.pack("<8sIIB7s16s16s16s16s", b"LPKSHHRH", 0, 0, 0, *([b""] * 5))
    values = [header_size, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, entry_array_offset, 0, 0, 0]
    data += struct.pack("<15Q", *values)
    return data.ljust(240, b"\x00")


def _CreateObject(object_type, values_data, object_flags=0):
    """Creates object data.

    Args:
      object_type (int): object type.
      values_data (bytes): data that follows the object header.
      object_flags (Optional[int]): object flags.

    Returns:
      bytes: object data.
    """
    header = struct.pack(
        "<BB6sQ", object_type, object_flags, b"", 16 + len(values_data)
    )
    return header + values_data


class SystemdJournalFileTest(test_lib.BaseTestCase):
    """Systemd journal file tests."""

    # pylint: disable=protected-access

    def testFormatIntegerAsObjectFlags(self):
        """Tests the _FormatIntegerAsObjectFlags function."""
        test_file = systemd.SystemdJournalFile()

        for object_flags, expected_value in (
            (1, "0x01 (OBJECT_COMPRESSED_XZ)"),
            (2, "0x02 (OBJECT_COMPRESSED_LZ4)"),
            (4, "0x04 (UNKNOWN)"),
        ):
            formatted_value = test_file._FormatIntegerAsObjectFlags(object_flags)
            self.assertEqual(formatted_value, expected_value)

        formatted_value, _ = test_file._FormatIntegerAsObjectFlags(0)
        self.assertEqual(formatted_value, "0x00")

    def testFormatIntegerAsObjectType(self):
        """Tests the _FormatIntegerAsObjectType function."""
        test_file = systemd.SystemdJournalFile()

        formatted_value = test_file._FormatIntegerAsObjectType(6)
        self.assertEqual(formatted_value, "6 (OBJECT_ENTRY_ARRAY)")

        formatted_value = test_file._FormatIntegerAsObjectType(8)
        self.assertEqual(formatted_value, "8 (UNKNOWN)")

    def testReadFileHeader(self):
        """Tests the _ReadFileHeader function."""
        for header_size, format_version in ((208, None), (224, 187), (240, 189)):
            test_file = systemd.SystemdJournalFile()
            file_header = test_file._ReadFileHeader(
                io.BytesIO(_CreateFileHeader(header_size=header_size))
            )

            self.assertEqual(file_header.header_size, header_size)
            self.assertEqual(test_file._format_version, format_version)

        test_file = systemd.SystemdJournalFile()
        data = _CreateFileHeader(header_size=100)
        with self.assertRaisesRegex(errors.ParseError, "header size: 100"):
            test_file._ReadFileHeader(io.BytesIO(data))

    def testReadFileObject(self):
        """Tests the ReadFileObject function."""
        # Two entry arrays, where the first contains an unused (0) offset.
        first_array = _CreateObject(6, struct.pack("<QQ", 272, 0))
        second_array = _CreateObject(6, struct.pack("<QQ", 0, 304))
        entry_object = _CreateObject(
            3, struct.pack("<QQQ16sQQQ", 1, 0, 0, b"", 0, 384, 0x1234)
        )
        data_object = _CreateObject(
            1, struct.pack("<6Q", 0, 0, 0, 0, 0, 1) + b"MESSAGE=test"
        )
        data = b"".join(
            [_CreateFileHeader(), first_array, second_array, entry_object, data_object]
        )

        output_writer = test_lib.TestOutputWriter()
        test_file = systemd.SystemdJournalFile(debug=True, output_writer=output_writer)
        test_file.ReadFileObject(io.BytesIO(data))

        output = "".join(output_writer.output)
        self.assertRegex(output, "Entry object offset: 0\t+: .*0x00000130")
        self.assertRegex(output, "Entry item: 0 object offset\t+: .*0x00000180")
        self.assertRegex(output, "Entry item: 0 hash\t+: .*0x00001234")
        self.assertEqual(output.count("Reading entry array object at"), 2)
        self.assertEqual(output.count("Reading entry object at"), 1)
        self.assertEqual(output.count("Reading data object at"), 1)

    def testReadObjectHeader(self):
        """Tests the _ReadObjectHeader function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = systemd.SystemdJournalFile(debug=True, output_writer=output_writer)

        object_header = test_file._ReadObjectHeader(
            io.BytesIO(_CreateObject(7, b"")), 0
        )

        self.assertEqual(object_header.object_type, 7)
        self.assertEqual(object_header.data_size, 16)
        self.assertIn("7 (OBJECT_TAG)", "".join(output_writer.output))

    def testReadObjectsWithUnsupportedValues(self):
        """Tests the object read functions with unsupported values."""
        test_file = systemd.SystemdJournalFile()

        for function, object_type, values_size, object_flags in (
            (test_file._ReadDataObject, 1, 48, 4),
            (test_file._ReadEntryArrayObject, 6, 8, 1),
            (test_file._ReadEntryObject, 3, 48, 1),
        ):
            values_data = bytes(values_size)

            data = _CreateObject(2, values_data)
            with self.assertRaisesRegex(errors.ParseError, "object type: 2"):
                function(io.BytesIO(data), 0)

            data = _CreateObject(object_type, values_data, object_flags=object_flags)
            with self.assertRaisesRegex(errors.ParseError, "object flags: 0x0"):
                function(io.BytesIO(data), 0)


if __name__ == "__main__":
    unittest.main()
