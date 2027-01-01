"""Tests for binary data format and file."""

import io
import unittest
import uuid

from dtfabric import errors as dtfabric_errors
from dtfabric.runtime import data_maps as dtfabric_data_maps
from dtfabric.runtime import fabric as dtfabric_fabric

from dtformats import data_format
from dtformats import errors

from tests import test_lib


class TestBinaryDataFormat(data_format.BinaryDataFormat):
    """Binary data format for testing."""

    _DEFINITION = b"""\
name: uint32
type: integer
attributes:
  format: unsigned
  size: 4
  units: bytes
---
name: point3d
type: structure
attributes:
  byte_order: little-endian
members:
- name: x
  data_type: uint32
- name: y
  data_type: uint32
- name: z
  data_type: uint32
---
name: shape3d
type: structure
attributes:
  byte_order: little-endian
members:
- name: number_of_points
  data_type: uint32
- name: points
  type: sequence
  element_data_type: point3d
  number_of_elements: shape3d.number_of_points
"""

    _FABRIC = dtfabric_fabric.DataTypeFabric(yaml_definition=_DEFINITION)


class ErrorBytesIO(io.BytesIO):
    """Bytes IO that errors."""

    # The following methods are part of the file-like object interface.
    # pylint: disable=invalid-name

    def read(self, size=None):  # pylint: disable=redundant-returns-doc,unused-argument
        """Reads bytes.

        Args:
          size (Optional[int]): number of bytes to read, where None represents
              all remaining bytes.

        Returns:
          bytes: bytes read.

        Raises:
          OSError: for testing.
        """
        raise OSError("Unable to read for testing purposes.")


class ErrorDataTypeMap(dtfabric_data_maps.DataTypeMap):
    """Data type map that errors."""

    def FoldByteStream(
        self, mapped_value, **unused_kwargs
    ):  # pylint: disable=redundant-returns-doc
        """Folds the data type into a byte stream.

        Args:
          mapped_value (object): mapped value.

        Returns:
          bytes: byte stream.

        Raises:
          FoldingError: if the data type definition cannot be folded into
              the byte stream.
        """
        raise dtfabric_errors.FoldingError(
            "Unable to fold to byte stream for testing purposes."
        )

    def MapByteStream(
        self, byte_stream, **unused_kwargs
    ):  # pylint: disable=redundant-returns-doc
        """Maps the data type on a byte stream.

        Args:
          byte_stream (bytes): byte stream.

        Returns:
          object: mapped value.

        Raises:
          dtfabric.MappingError: if the data type definition cannot be mapped on
              the byte stream.
        """
        raise dtfabric_errors.MappingError(
            "Unable to map byte stream for testing purposes."
        )


class ErrorDataTypeMapMixin:
    """Mixin for a binary data format of which specific data type maps error."""

    # Names of the data type maps that error.
    _error_data_type_maps = ()

    def _GetDataTypeMap(self, name):
        """Retrieves a data type map.

        Args:
          name (str): name of the data type as defined by the format definition.

        Returns:
          dtfabric.DataTypeMap: data type map, which errors if the name is in
              _error_data_type_maps.
        """
        if name in self._error_data_type_maps:
            return ErrorDataTypeMap(None)

        return super()._GetDataTypeMap(name)


class BinaryDataFormatTest(test_lib.BaseTestCase):
    """Binary data format tests."""

    # pylint: disable=protected-access

    def testDebugPrintData(self):
        """Tests the _DebugPrintData function."""
        output_writer = test_lib.TestOutputWriter()
        test_format = TestBinaryDataFormat(output_writer=output_writer)

        data = b"\x00\x01\x02\x03\x04\x05\x06"
        test_format._DebugPrintData("Description", data)

        expected_output = [
            (
                "Description:\n"
                "0x00000000  00 01 02 03 04 05 06                              "
                ".......\n\n"
            )
        ]
        self.assertEqual(output_writer.output, expected_output)

    def testDebugPrintDecimalValue(self):
        """Tests the _DebugPrintDecimalValue function."""
        output_writer = test_lib.TestOutputWriter()
        test_format = TestBinaryDataFormat(output_writer=output_writer)

        test_format._DebugPrintDecimalValue("Description", 1)

        expected_output = ["Description\t\t\t\t\t\t\t\t: 1\n"]
        self.assertEqual(output_writer.output, expected_output)

    # TODO add tests for _DebugPrintFiletimeValue
    # TODO add tests for _DebugPrintStructureObject
    # TODO add tests for _DebugPrintPosixTimeValue
    # TODO add tests for _DebugPrintText

    def testDebugPrintValue(self):
        """Tests the _DebugPrintValue function."""
        output_writer = test_lib.TestOutputWriter()
        test_format = TestBinaryDataFormat(output_writer=output_writer)

        test_format._DebugPrintValue("Description", "Value")

        expected_output = ["Description\t\t\t\t\t\t\t\t: Value\n"]
        self.assertEqual(output_writer.output, expected_output)

    def testDebugPrintText(self):
        """Tests the _DebugPrintText function."""
        output_writer = test_lib.TestOutputWriter()
        test_format = TestBinaryDataFormat(output_writer=output_writer)

        test_format._DebugPrintText("Text")

        expected_output = ["Text"]
        self.assertEqual(output_writer.output, expected_output)

    def testFormatDataInHexadecimal(self):
        """Tests the _FormatDataInHexadecimal function."""
        test_format = TestBinaryDataFormat()

        data = b"\x00\x01\x02\x03\x04\x05\x06"
        expected_formatted_data = (
            "0x00000000  00 01 02 03 04 05 06                              "
            ".......\n"
            "\n"
        )
        formatted_data, _ = test_format._FormatDataInHexadecimal(data)
        self.assertEqual(formatted_data, expected_formatted_data)

        data = b"\x00\x01\x02\x03\x04\x05\x06\x07\x08\x09"
        expected_formatted_data = (
            "0x00000000  00 01 02 03 04 05 06 07  08 09                    "
            "..........\n"
            "\n"
        )
        formatted_data, _ = test_format._FormatDataInHexadecimal(data)
        self.assertEqual(formatted_data, expected_formatted_data)

        data = b"\x00\x01\x02\x03\x04\x05\x06\x07\x08\x09\x0a\x0b\x0c\x0d\x0e\x0f"
        expected_formatted_data = (
            "0x00000000  00 01 02 03 04 05 06 07  08 09 0a 0b 0c 0d 0e 0f  "
            "................\n"
            "\n"
        )
        formatted_data, _ = test_format._FormatDataInHexadecimal(data)
        self.assertEqual(formatted_data, expected_formatted_data)

        data = (
            b"\x00\x01\x02\x03\x04\x05\x06\x07\x08\x09\x0a\x0b\x0c\x0d\x0e\x0f"
            b"\x00\x01\x02\x03\x04\x05\x06\x07\x08\x09\x0a\x0b\x0c\x0d\x0e\x0f"
            b"\x00\x01\x02\x03\x04\x05\x06\x07\x08\x09\x0a\x0b\x0c\x0d\x0e\x0f"
        )
        expected_formatted_data = (
            "0x00000000  00 01 02 03 04 05 06 07  08 09 0a 0b 0c 0d 0e 0f  "
            "................\n"
            "...\n"
            "0x00000020  00 01 02 03 04 05 06 07  08 09 0a 0b 0c 0d 0e 0f  "
            "................\n"
            "\n"
        )
        formatted_data, _ = test_format._FormatDataInHexadecimal(data)
        self.assertEqual(formatted_data, expected_formatted_data)

    # TODO: add tests for _FormatArrayOfIntegersAsDecimals
    # TODO: add tests for _FormatArrayOfIntegersAsOffsets

    def testFormatArrayOfIntegersAsIPv4Address(self):
        """Tests the _FormatArrayOfIntegersAsIPv4Address function."""
        test_format = TestBinaryDataFormat()

        ip_address, _ = test_format._FormatArrayOfIntegersAsIPv4Address(
            [0xC0, 0xA8, 0xCC, 0x62]
        )
        self.assertEqual(ip_address, "192.168.204.98")

    def testFormatArrayOfIntegersAsIPv6Address(self):
        """Tests the _FormatArrayOfIntegersAsIPv6Address function."""
        test_format = TestBinaryDataFormat()

        ip_address, _ = test_format._FormatArrayOfIntegersAsIPv6Address(
            [
                0x20,
                0x01,
                0x0D,
                0xB8,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0xFF,
                0x00,
                0x00,
                0x42,
                0x83,
                0x29,
            ]
        )
        self.assertEqual(ip_address, "2001:0db8:0000:0000:0000:ff00:0042:8329")

    # TODO: add tests for _FormatFloatingPoint
    # TODO: add tests for _FormatIntegerAsDecimal
    # TODO: add tests for _FormatIntegerAsFiletime
    # TODO: add tests for _FormatIntegerAsHexadecimal2
    # TODO: add tests for _FormatIntegerAsHexadecimal4
    # TODO: add tests for _FormatIntegerAsHexadecimal8
    # TODO: add tests for _FormatIntegerAsHFSTime
    # TODO: add tests for _FormatIntegerAsPosixTime
    # TODO: add tests for _FormatIntegerAsPosixTimeInMicroseconds
    # TODO: add tests for _FormatIntegerAsPosixTimeInNanoseconds
    # TODO: add tests for _FormatIntegerAsOffset

    def testFormatStreamAsString(self):
        """Tests the _FormatStreamAsString function."""
        test_format = TestBinaryDataFormat()

        formatted_stream = test_format._FormatStreamAsString(
            b"ASL DB\x00\x00\x00\x00\x00\x00"
        )
        self.assertEqual(formatted_stream, "ASL DB\\x00\\x00\\x00\\x00\\x00\\x00")

    # TODO: add tests for _FormatString
    # TODO: add tests for _FormatStructureObject
    # TODO: add tests for _FormatUUIDAsString
    # TODO: add tests for _FormatValue
    # TODO: add tests for _GetDataTypeMap

    def testReadData(self):
        """Tests the _ReadData function."""
        output_writer = test_lib.TestOutputWriter()
        test_format = TestBinaryDataFormat(debug=True, output_writer=output_writer)

        data_type_map = test_format._GetDataTypeMap("point3d")
        data_size = data_type_map.GetSizeHint()

        file_object = io.BytesIO(b"\x01\x00\x00\x00\x02\x00\x00\x00\x03\x00\x00\x00")

        test_format._ReadData(file_object, 0, data_size, "point3d")

        # Test with missing file-like object.
        with self.assertRaises(ValueError):
            test_format._ReadData(None, 0, data_size, "point3d")

        # Test with file-like object with insufficient data.
        file_object = io.BytesIO(b"\x01\x00\x00\x00\x02\x00\x00\x00\x03\x00\x00")

        with self.assertRaises(errors.ParseError):
            test_format._ReadData(file_object, 0, data_size, "point3d")

        # Test with file-like object that raises an OSError.
        file_object = ErrorBytesIO(b"\x01\x00\x00\x00\x02\x00\x00\x00\x03\x00\x00\x00")

        with self.assertRaises(errors.ParseError):
            test_format._ReadData(file_object, 0, data_size, "point3d")

    def testReadStructureFromByteStream(self):
        """Tests the _ReadStructureFromByteStream function."""
        output_writer = test_lib.TestOutputWriter()
        test_format = TestBinaryDataFormat(debug=True, output_writer=output_writer)

        data_type_map = test_format._GetDataTypeMap("point3d")
        test_format._ReadStructureFromByteStream(
            b"\x01\x00\x00\x00\x02\x00\x00\x00\x03\x00\x00\x00",
            0,
            data_type_map,
            "point3d",
        )

        # Test with missing byte stream.
        with self.assertRaises(ValueError):
            test_format._ReadStructureFromByteStream(None, 0, data_type_map, "point3d")

        # Test with missing data map type.
        with self.assertRaises(ValueError):
            test_format._ReadStructureFromByteStream(
                b"\x01\x00\x00\x00\x02\x00\x00\x00\x03\x00\x00\x00", 0, None, "point3d"
            )

        # Test with data type map that raises an dtfabric.MappingError.
        data_type_map = ErrorDataTypeMap(None)

        with self.assertRaises(errors.ParseError):
            test_format._ReadStructureFromByteStream(
                b"\x01\x00\x00\x00\x02\x00\x00\x00\x03\x00\x00\x00",
                0,
                data_type_map,
                "point3d",
            )

    def testReadStructureFromFileObject(self):
        """Tests the _ReadStructureFromFileObject function."""
        output_writer = test_lib.TestOutputWriter()
        test_format = TestBinaryDataFormat(debug=True, output_writer=output_writer)

        file_object = io.BytesIO(b"\x01\x00\x00\x00\x02\x00\x00\x00\x03\x00\x00\x00")

        data_type_map = test_format._GetDataTypeMap("point3d")
        test_format._ReadStructureFromFileObject(
            file_object, 0, data_type_map, "point3d"
        )

        file_object = io.BytesIO(
            b"\x03\x00\x00\x00"
            b"\x01\x00\x00\x00\x02\x00\x00\x00\x03\x00\x00\x00"
            b"\x04\x00\x00\x00\x05\x00\x00\x00\x06\x00\x00\x00"
            b"\x06\x00\x00\x00\x07\x00\x00\x00\x08\x00\x00\x00"
        )

        data_type_map = test_format._GetDataTypeMap("shape3d")
        test_format._ReadStructureFromFileObject(
            file_object, 0, data_type_map, "shape3d"
        )

    # TODO: add tests for _ReadStructureObjectFromFileObject
    # TODO: add tests for ReadDebugInformationFile
    # TODO: add tests for ReadDefinitionFile


class BinaryDataFileTest(test_lib.BaseTestCase):
    """Binary data file tests."""

    def testOpenClose(self):
        """Tests the Open and Close functions."""
        test_file = data_format.BinaryDataFile()

        test_file_path = self._GetTestFilePath(["cpio", "syslog.bin.cpio"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)

        with self.assertRaises(OSError):
            test_file.Open(test_file_path)

        test_file.Close()

        with self.assertRaises(OSError):
            test_file.Close()


class BinaryDataFormatFormattingTest(test_lib.BaseTestCase):
    """Binary data format value formatting tests."""

    # pylint: disable=protected-access

    def testDebugPrintTimeValues(self):
        """Tests the FILETIME and POSIX time debug print functions."""
        output_writer = test_lib.TestOutputWriter()
        test_format = TestBinaryDataFormat(output_writer=output_writer)

        for value, expected_string in (
            (0, "Not set (0)"),
            (0x7FFFFFFFFFFFFFFF, "Never (0x7fffffffffffffff)"),
            (10000000, "1601-01-01 00:00:01.0000000 UTC"),
        ):
            output_writer.output = []
            test_format._DebugPrintFiletimeValue("Time", value)
            self.assertEqual(
                output_writer.output, [f"Time\t\t\t\t\t\t\t\t\t: {expected_string:s}\n"]
            )

        for value, expected_string in (
            (0, "Not set (0)"),
            (1, "1970-01-01 00:00:01 UTC"),
        ):
            output_writer.output = []
            test_format._DebugPrintPosixTimeValue("Time", value)
            self.assertEqual(
                output_writer.output, [f"Time\t\t\t\t\t\t\t\t\t: {expected_string:s}\n"]
            )

    def testFormatIntegerAsTime(self):
        """Tests the integer as date and time formatting functions."""
        test_format = TestBinaryDataFormat()

        self.assertEqual(
            test_format._FormatIntegerAsFiletime(0), ("Not set (0)", False)
        )
        self.assertEqual(
            test_format._FormatIntegerAsFiletime(0x7FFFFFFFFFFFFFFF),
            ("Never (0x7fffffffffffffff)", False),
        )
        self.assertEqual(
            test_format._FormatIntegerAsFiletime(10000000),
            ("1601-01-01 00:00:01.0000000 UTC", False),
        )

        for function, value, expected_string in (
            (test_format._FormatIntegerAsHFSTime, 1, "1904-01-01 00:00:01 UTC"),
            (test_format._FormatIntegerAsPosixTime, 1, "1970-01-01 00:00:01 UTC"),
            (
                test_format._FormatIntegerAsPosixTimeInMicroseconds,
                1,
                "1970-01-01 00:00:00.000001 UTC",
            ),
            (
                test_format._FormatIntegerAsPosixTimeInNanoseconds,
                1,
                "1970-01-01 00:00:00.000000001 UTC",
            ),
        ):
            self.assertEqual(function(0), "Not set (0)")
            self.assertEqual(function(value), expected_string)

        # A HFS time that is out of bounds is formatted as hexadecimal.
        self.assertEqual(test_format._FormatIntegerAsHFSTime(1 << 40), "0x10000000000")

    def testFormatFiletimeOutOfBounds(self):
        """Tests the FILETIME functions with an out of bounds value."""
        output_writer = test_lib.TestOutputWriter()
        test_format = TestBinaryDataFormat(output_writer=output_writer)

        self.assertEqual(
            test_format._FormatIntegerAsFiletime(1 << 64),
            ("0x10000000000000000", False),
        )

        test_format._DebugPrintFiletimeValue("Time", 1 << 64)
        self.assertEqual(
            output_writer.output, ["Time\t\t\t\t\t\t\t\t\t: 0x10000000000000000\n"]
        )

    def testFormatValues(self):
        """Tests the other formatting functions."""
        test_format = TestBinaryDataFormat()

        self.assertEqual(
            test_format._FormatArrayOfIntegersAsOffsets([1, 16]),
            ("1 (0x00000001), 16 (0x00000010)", False),
        )
        self.assertEqual(test_format._FormatIntegerAsOffset(16), "16 (0x00000010)")

        formatted_data, _ = test_format._FormatDataInHexadecimal("AB")
        self.assertTrue(formatted_data.startswith("0x00000000  41 42 "))

        test_uuid = uuid.UUID("01234567-89ab-cdef-0123-456789abcdef")
        self.assertEqual(
            test_format._FormatUUIDAsString(test_uuid),
            "01234567-89ab-cdef-0123-456789abcdef",
        )

    def testFormatStructureObjectWithMultilineValue(self):
        """Tests the _FormatStructureObject function with a multiline value."""

        class TestCustomFormat(TestBinaryDataFormat):
            """Binary data format with a custom format callback."""

            def _FormatCustomValue(self, unused_value):
                """Formats a value on multiple lines.

                Args:
                  unused_value (object): value.

                Returns:
                  tuple[str, bool]: formatted value and False to indicate no alignment.
                """
                return "a\nb\n\n", False

        test_format = TestCustomFormat()
        data_type_map = test_format._GetDataTypeMap("point3d")
        structure_object = data_type_map.CreateStructureValues(x=1, y=2, z=3)

        text = test_format._FormatStructureObject(
            structure_object, [("x", "Value", "_FormatCustomValue")]
        )
        self.assertEqual(text, "Value\t\t\t\t\t\t\t\t\t: a\nb\n\n")

    def testGetDataTypeMapWithoutFabric(self):
        """Tests the _GetDataTypeMap function without a fabric."""
        test_format = data_format.BinaryDataFormat()

        with self.assertRaisesRegex(RuntimeError, "_FABRIC"):
            test_format._GetDataTypeMap("point3d")

    def testReadStructureFromFileObjectWithoutProgress(self):
        """Tests the _ReadStructureFromFileObject function without progress."""

        class TestDataTypeMap(ErrorDataTypeMap):
            """Data type map that always requires more data of the same size."""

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

                Raises:
                  ByteStreamTooSmallError: for testing.
                """
                raise dtfabric_errors.ByteStreamTooSmallError("too small")

        test_format = TestBinaryDataFormat()

        with self.assertRaisesRegex(errors.ParseError, "Unable to read test at"):
            test_format._ReadStructureFromFileObject(
                io.BytesIO(bytes(4)), 0, TestDataTypeMap(None), "test"
            )

    def testReadFilesWithoutFilename(self):
        """Tests the read definition file functions without a filename."""
        self.assertEqual(TestBinaryDataFormat.ReadDebugInformationFile(None), {})
        self.assertIsNone(TestBinaryDataFormat.ReadDefinitionFile(None))

    def testFormatNegativePosixTimeOutOfBounds(self):
        """Tests the POSIX time functions with an out of bounds value."""
        output_writer = test_lib.TestOutputWriter()
        test_format = TestBinaryDataFormat(output_writer=output_writer)

        # Signed timestamps that dfDateTime cannot represent.
        for function, value in (
            (test_format._FormatIntegerAsPosixTime, -(1 << 63)),
            (test_format._FormatIntegerAsPosixTimeInMicroseconds, -(1 << 63)),
            (test_format._FormatIntegerAsPosixTimeInNanoseconds, -(1 << 100)),
        ):
            formatted_value = function(value)
            self.assertIn("0x", formatted_value)
            self.assertIn(f"{-value:x}", formatted_value)

        test_format._DebugPrintPosixTimeValue("Time", -(1 << 63))
        self.assertRegex(output_writer.output[0], "0x-?8000000000000000\n")


if __name__ == "__main__":
    unittest.main()
