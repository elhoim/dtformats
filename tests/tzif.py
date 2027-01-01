"""Tests for Time zone information files (TZif)."""

import io
import struct
import unittest

from dtformats import errors
from dtformats import tzif

from tests import data_format as data_format_test
from tests import test_lib


class TimeZoneInformationFileTest(test_lib.BaseTestCase):
    """Time zone information file (TZif) tests."""

    # pylint: disable=protected-access

    def testDebugPrintFileHeader(self):
        """Tests the _DebugPrintFileHeader function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = tzif.TimeZoneInformationFile(output_writer=output_writer)

        data_type_map = test_file._GetDataTypeMap("tzif_file_header")

        file_header = data_type_map.CreateStructureValues(
            format_version=0x32,
            number_of_leap_seconds=1,
            number_of_local_time_types=2,
            number_of_standard_time_indicators=3,
            number_of_transition_times=4,
            number_of_utc_time_indicators=5,
            signature=b"TZif",
            time_zone_abbreviation_strings_size=6,
            unknown1=(b"\x00\x01\x02\x03\x04\x05\x06\x07\x08\x09\x0a\x0b\x0c\x0d\x0e"),
        )

        test_file._DebugPrintFileHeader(file_header)

    # TODO: add tests for _DebugPrintTransitionTimeIndex
    # TODO: add tests for _DebugPrintTransitionTimes

    def testReadFileHeader(self):
        """Tests the _ReadFileHeader function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = tzif.TimeZoneInformationFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["localtime.tzif"])
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            test_file._ReadFileHeader(file_object)

    # TODO: add tests for _ReadLeapSecondRecords
    # TODO: add tests for _ReadLocalTimeTypesTable
    # TODO: add tests for _ReadStandardTimeIndicators
    # TODO: add tests for _ReadTransitionTimeIndex
    # TODO: add tests for _ReadTimeZoneAbbreviationStrings
    # TODO: add tests for _ReadTimeZoneInformation32bit
    # TODO: add tests for _ReadTimeZoneInformation64bit
    # TODO: add tests for _ReadTransitionTimes32bit
    # TODO: add tests for _ReadTransitionTimes64bit
    # TODO: add tests for _ReadUTCTimeIndicators

    def testReadFileObject(self):
        """Tests the ReadFileObject function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = tzif.TimeZoneInformationFile(
            debug=True, output_writer=output_writer
        )

        test_file_path = self._GetTestFilePath(["localtime.tzif"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)


class TimeZoneInformationFileErrorTest(test_lib.BaseTestCase):
    """Time zone information file (TZif) error tests."""

    # pylint: disable=protected-access

    def testReadFileHeaderWithUnsupportedValues(self):
        """Tests the _ReadFileHeader function with unsupported values."""
        test_file = tzif.TimeZoneInformationFile()

        data = struct.pack(">4sB15x6I", b"TZix", 0x32, 0, 0, 0, 0, 0, 0)
        with self.assertRaisesRegex(errors.ParseError, "file signature"):
            test_file._ReadFileHeader(io.BytesIO(data))

        data = struct.pack(">4sB15x6I", b"TZif", 0x31, 0, 0, 0, 0, 0, 0)
        with self.assertRaisesRegex(errors.ParseError, "format version: 49"):
            test_file._ReadFileHeader(io.BytesIO(data))

    def testReadTransitionTimesWithMappingError(self):
        """Tests the transition time functions with a mapping error."""

        class TestTimeZoneInformationFile(
            data_format_test.ErrorDataTypeMapMixin, tzif.TimeZoneInformationFile
        ):
            """Time zone information file where the times cannot be mapped."""

            _error_data_type_maps = (
                "tzif_transition_time_index",
                "tzif_transition_times_32bit",
                "tzif_transition_times_64bit",
            )

        test_file = TestTimeZoneInformationFile()
        data_type_map = tzif.TimeZoneInformationFile()._GetDataTypeMap(
            "tzif_file_header"
        )
        file_header = data_type_map.CreateStructureValues(number_of_transition_times=1)

        for function, error_message in (
            (test_file._ReadTransitionTimeIndex, "transition time index"),
            (test_file._ReadTransitionTimes32bit, "32-bit transition times"),
            (test_file._ReadTransitionTimes64bit, "64-bit transition times"),
        ):
            with self.assertRaisesRegex(errors.ParseError, error_message):
                function(io.BytesIO(bytes(8)), file_header)


if __name__ == "__main__":
    unittest.main()
