"""Tests for Windows Defender scan DetectionHistory files."""

import io
import struct
import unittest
import uuid

from dtformats import detection_history

from tests import test_lib


def _CreateValue(data_type, data):
    """Creates detection history value data.

    Args:
      data_type (int): data type.
      data (bytes): value data.

    Returns:
      bytes: value data, aligned to 8 bytes.
    """
    value_data = struct.pack("<II", len(data), data_type) + data
    return value_data.ljust((len(value_data) + 7) & ~7, b"\x00")


def _CreateString(string):
    """Creates a detection history string value.

    Args:
      string (str): string.

    Returns:
      bytes: value data.
    """
    # Without end-of-string character, since the definition cannot map a UTF-16
    # string that has one and ends with an ASCII character.
    return _CreateValue(0x15, string.encode("utf-16-le"))


def _CreateThreatTrackingValue(key, value_type, data):
    """Creates a threat tracking value.

    Args:
      key (str): key.
      value_type (int): value type.
      data (bytes): value data.

    Returns:
      bytes: threat tracking value data.
    """
    key_data = key.encode("utf-16-le")
    return b"".join(
        [
            struct.pack("<I", len(key_data)),
            key_data,
            struct.pack("<I", value_type),
            data,
        ]
    )


class WindowsDefenderScanDetectionHistoryFileTest(test_lib.BaseTestCase):
    """Windows Defender scan DetectionHistory file tests."""

    # pylint: disable=protected-access

    def _CreateTestFile(self):
        """Creates a test file with debug output.

        Returns:
          tuple[WindowsDefenderScanDetectionHistoryFile, TestOutputWriter]: test
              file and output writer.
        """
        output_writer = test_lib.TestOutputWriter()
        test_file = detection_history.WindowsDefenderScanDetectionHistoryFile(
            debug=True, output_writer=output_writer
        )
        return test_file, output_writer

    def _CheckThreatTrackingValues(self, output):
        """Checks the debug output of the threat tracking values.

        Args:
          output (str): debug output.
        """
        for key, value_integer in (("Byte", 1), ("Number", 2)):
            self.assertRegex(
                output,
                f": {key:s}\nValue type\t+: .*\nValue integer\t+: {value_integer:d}\n",
            )

    def testReadValue(self):
        """Tests the _ReadValue function."""
        test_file, _ = self._CreateTestFile()
        test_uuid = uuid.UUID("01234567-89ab-cdef-0123-456789abcdef")

        for data, expected_value in (
            (_CreateValue(0, struct.pack("<I", 5)), 5),
            (_CreateValue(8, struct.pack("<Q", 6)), 6),
            (_CreateValue(0x0A, struct.pack("<Q", 7)), 7),
            (_CreateString("text"), "text"),
            (_CreateValue(0x1E, test_uuid.bytes_le), test_uuid),
        ):
            value = test_file._ReadValue(io.BytesIO(data), 0)
            self.assertEqual(value, expected_value)

        value = test_file._ReadValue(io.BytesIO(_CreateValue(0x28, b"blob")), 0)
        self.assertEqual(bytes(value), b"blob")

    def testReadThreatTrackingData(self):
        """Tests the _ReadThreatTrackingData function."""
        values_data = b"".join(
            [
                _CreateThreatTrackingValue("Byte", 5, b"\x01"),
                _CreateThreatTrackingValue("Number", 3, struct.pack("<I", 2)),
            ]
        )

        # Without header the data starts with the values data size.
        test_file, output_writer = self._CreateTestFile()
        data = struct.pack("<I", 4 + len(values_data)) + values_data
        test_file._ReadThreatTrackingData(data, 0x100)

        output = "".join(output_writer.output)
        self.assertIn("offset: 256 (0x00000100)", output)
        self._CheckThreatTrackingValues(output)

        # With header the values data size is 1 and the header is 20 bytes.
        test_file, output_writer = self._CreateTestFile()
        header = struct.pack(
            "<IIIII", 1, 20, len(values_data), 24 + len(values_data), 0
        )
        data = header + bytes(4) + values_data
        test_file._ReadThreatTrackingData(data, 0)

        output = "".join(output_writer.output)
        self._CheckThreatTrackingValues(output)

    def testReadThreatTrackingHeaderWithAdditionalData(self):
        """Tests the _ReadThreatTrackingHeader function with a larger header."""
        test_file, _ = self._CreateTestFile()

        header = test_file._ReadThreatTrackingHeader(
            struct.pack("<IIIII", 1, 24, 0, 28, 0) + bytes(4)
        )

        self.assertEqual(header.header_size, 24)
        self.assertEqual(header.total_data_size, 28)

    def testReadFileObject(self):
        """Tests the ReadFileObject function."""
        tracking_value = _CreateThreatTrackingValue("Key", 5, b"\x01")
        tracking_data = struct.pack("<I", 4 + len(tracking_value)) + tracking_value

        magic = _CreateString("Magic.Version:1.2")
        data = b"".join(
            [
                _CreateValue(8, struct.pack("<Q", 1234)),
                magic,
                _CreateString("threat"),
                _CreateString("other"),
                _CreateString("other"),
                _CreateValue(0, struct.pack("<I", 8)),
                magic,
                _CreateString("file"),
                _CreateString("C:\\file"),
                _CreateString("other"),
                _CreateValue(0, struct.pack("<I", len(tracking_data))),
                _CreateValue(0x28, tracking_data),
                # A third magic value does not add a new value set.
                magic,
                _CreateString("again"),
            ]
        )
        test_file, output_writer = self._CreateTestFile()
        test_file._file_size = len(data)
        test_file.ReadFileObject(io.BytesIO(data))

        output = "".join(output_writer.output)
        self.assertRegex(output, "Threat identifier\t+: 1234\n")
        self.assertRegex(output, "Threat name\t+: threat\n")
        self.assertRegex(output, "Category\t+: 8 \\(TROJAN\\)\n")
        self.assertRegex(output, "Resource type\t+: file\n")
        self.assertRegex(output, "Resource location\t+: C:\\\\file\n")
        self.assertRegex(output, "UNKNOWN_2_3\t+: other\n")
        self.assertIn("Reading threat tracking data", output)
        self.assertRegex(output, "Resource type\t+: again\n")


if __name__ == "__main__":
    unittest.main()
