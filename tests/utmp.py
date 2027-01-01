"""Tests for utmp files."""

import io
import struct
import unittest

from dtformats import errors
from dtformats import utmp

from tests import test_lib


class LinuxLibc6UtmpFileTest(test_lib.BaseTestCase):
    """Linux libc6 utmp file tests."""

    # pylint: disable=protected-access

    def testDebugPrintEntry(self):
        """Tests the _DebugPrintEntry function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = utmp.LinuxLibc6UtmpFile(output_writer=output_writer)

        data_type_map = test_file._GetDataTypeMap("linux_libc6_utmp_entry_32bit_le")

        entry = data_type_map.CreateStructureValues(
            ip_address=test_file._EMPTY_IP_ADDRESS,
            exit_status=5,
            hostname=b"host",
            microseconds=8,
            pid=2,
            session=6,
            terminal=b"vty",
            terminal_identifier=3,
            termination_status=4,
            timestamp=7,
            type=1,
            unknown1=b"unknown",
            username=b"user",
        )
        test_file._DebugPrintEntry(entry)

    def testDecodeString(self):
        """Tests the _DecodeString function."""
        test_file = utmp.LinuxLibc6UtmpFile()

        string = test_file._DecodeString(b"test\x00")
        self.assertEqual(string, "test")

    def testReadEntries(self):
        """Tests the _ReadEntries function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = utmp.LinuxLibc6UtmpFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["utmp-linux_libc6"])
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            test_file._file_size = 5376
            test_file._ReadEntries(file_object)

    def testReadFileObject(self):
        """Tests the ReadFileObject."""
        output_writer = test_lib.TestOutputWriter()
        test_file = utmp.LinuxLibc6UtmpFile(debug=True, output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["utmp-linux_libc6"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)


class MacOSXUtmpxFileTest(test_lib.BaseTestCase):
    """Mac OS X 10.5 utmpx file tests."""

    # pylint: disable=protected-access

    def testDebugPrintEntry(self):
        """Tests the _DebugPrintEntry function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = utmp.MacOSXUtmpxFile(output_writer=output_writer)

        data_type_map = test_file._GetDataTypeMap("macosx_utmpx_entry")

        entry = data_type_map.CreateStructureValues(
            hostname=b"host",
            microseconds=1,
            pid=2,
            terminal=b"vty",
            terminal_identifier=3,
            timestamp=4,
            type=5,
            unknown1=6,
            unknown2=b"unknown",
            username=b"user",
        )
        test_file._DebugPrintEntry(entry)

    def testDecodeString(self):
        """Tests the _DecodeString function."""
        test_file = utmp.MacOSXUtmpxFile()

        string = test_file._DecodeString(b"test\x00")
        self.assertEqual(string, "test")

    def testReadEntries(self):
        """Tests the _ReadEntries function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = utmp.MacOSXUtmpxFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["utmpx-macosx10.5"])
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            test_file._ReadEntries(file_object)

    def testReadFileObject(self):
        """Tests the ReadFileObject."""
        output_writer = test_lib.TestOutputWriter()
        test_file = utmp.MacOSXUtmpxFile(debug=True, output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["utmpx-macosx10.5"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)


class UtmpFileErrorTest(test_lib.BaseTestCase):
    """Utmp file error and format variant tests."""

    # pylint: disable=protected-access

    def testDecodeStringWithInvalidData(self):
        """Tests the _DecodeString function with invalid data."""
        for test_file in (utmp.LinuxLibc6UtmpFile(), utmp.MacOSXUtmpxFile()):
            self.assertEqual(test_file._DecodeString(b"\xff\x00"), "INVALID")

    def testReadEntries64bit(self):
        """Tests the _ReadEntries function with 64-bit entries."""
        entry = struct.pack(
            "<iI32sI32s256shhqqq16s24s",
            7,
            1234,
            b"pts/0",
            1,
            b"someuser",
            b"somehost",
            0,
            0,
            5,
            0,
            0,
            b"\x7f\x00\x00\x01",
            b"",
        )
        output_writer = test_lib.TestOutputWriter()
        test_file = utmp.LinuxLibc6UtmpFile(debug=True, output_writer=output_writer)
        test_file._file_size = len(entry)

        test_file._ReadEntries(io.BytesIO(entry))

        output = "".join(output_writer.output)
        self.assertIn(": someuser\n", output)
        self.assertIn(": somehost\n", output)
        self.assertIn("127.0.0.1", output)

    def testReadEntriesWithUnknownFormat(self):
        """Tests the _ReadEntries function with an unknown entry size."""
        test_file = utmp.LinuxLibc6UtmpFile()

        # A size that is not, or that is both, a multiple of 384 and 400 bytes.
        for file_size in (383, 9600):
            test_file._file_size = file_size

            with self.assertRaisesRegex(errors.ParseError, "libc6 utmp format"):
                test_file._ReadEntries(io.BytesIO(bytes(file_size)))

    def testReadEntriesWithUnsupportedUtmpxHeader(self):
        """Tests the _ReadEntries function with an unsupported utmpx header."""
        test_file = utmp.MacOSXUtmpxFile()
        test_file._file_size = 628

        for username, login_type, error_message in (
            (b"utmp", 10, "header signature"),
            (b"utmpx-1.00", 7, "type of login"),
        ):
            data = struct.pack(
                "<256sI32sIhhii", username, 0, b"", 0, login_type, 0, 0, 0
            )

            with self.assertRaisesRegex(errors.ParseError, error_message):
                test_file._ReadEntries(io.BytesIO(data.ljust(628, b"\x00")))


if __name__ == "__main__":
    unittest.main()
