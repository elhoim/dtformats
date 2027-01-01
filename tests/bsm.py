"""Tests for BSM event auditing files."""

import io
import struct
import unittest

from dtformats import bsm
from dtformats import errors

from tests import data_format as data_format_test
from tests import test_lib


class BSMEventAuditingFileTest(test_lib.BaseTestCase):
    """BSM event auditing file tests."""

    # pylint: disable=protected-access

    def testFormatArrayOfIntegersAsIPAddress(self):
        """Tests the _FormatArrayOfIntegersAsIPAddress function."""
        test_file = bsm.BSMEventAuditingFile()

        ip_address = [127, 0, 0, 1]
        formatted_ip_address, _ = test_file._FormatArrayOfIntegersAsIPAddress(
            ip_address
        )
        self.assertEqual(formatted_ip_address, "127.0.0.1")

        ip_address = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1]
        formatted_ip_address, _ = test_file._FormatArrayOfIntegersAsIPAddress(
            ip_address
        )
        self.assertEqual(
            formatted_ip_address, "0000:0000:0000:0000:0000:0000:0000:0001"
        )

        ip_address = []
        formatted_ip_address, _ = test_file._FormatArrayOfIntegersAsIPAddress(
            ip_address
        )
        self.assertIsNone(formatted_ip_address)

    def testFormatIntegerAsEventType(self):
        """Tests the _FormatIntegerAsEventType function."""
        test_file = bsm.BSMEventAuditingFile()

        formatted_event_type = test_file._FormatIntegerAsEventType(1)
        self.assertEqual(formatted_event_type, "0x0001 (exit(2))")

    def testFormatIntegerAsNetType(self):
        """Tests the _FormatIntegerAsNetType function."""
        test_file = bsm.BSMEventAuditingFile()

        formatted_net_type, _ = test_file._FormatIntegerAsNetType(4)
        self.assertEqual(formatted_net_type, "4")

        with self.assertRaises(errors.ParseError):
            test_file._FormatIntegerAsNetType(0)

    def testFormatString(self):
        """Tests the _FormatString function."""
        test_file = bsm.BSMEventAuditingFile()

        formatted_string = test_file._FormatString("string\x00")
        self.assertEqual(formatted_string, "string")

    def testReadRecord(self):
        """Tests the _ReadRecord function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = bsm.BSMEventAuditingFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["openbsm.bsm"])
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            test_file._ReadRecord(file_object, 0)

    def testReadToken(self):
        """Tests the _ReadToken function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = bsm.BSMEventAuditingFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["openbsm.bsm"])
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            token = test_file._ReadToken(file_object, 0)

            self.assertIsNotNone(token)
            self.assertEqual(token.token_type, 20)

    def testReadFileObjectWithOpenBSM(self):
        """Tests the ReadFileObject function with an Open BSM file ."""
        output_writer = test_lib.TestOutputWriter()
        test_file = bsm.BSMEventAuditingFile(debug=True, output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["openbsm.bsm"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)

    def testReadFileObjectWithAppleBSM(self):
        """Tests the ReadFileObject function with an Apple BSM file."""
        output_writer = test_lib.TestOutputWriter()
        test_file = bsm.BSMEventAuditingFile(debug=True, output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["apple.bsm"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)

    def testReadRecordWithInvalidValues(self):
        """Tests the _ReadRecord function with invalid record values."""
        test_file_path = self._GetTestFilePath(["openbsm.bsm"])
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            data = file_object.read()

        record_size = struct.unpack(">I", data[1:5])[0]
        record = data[:record_size]
        test_file = bsm.BSMEventAuditingFile()

        # Starts with the trailer token instead of a header token.
        with self.assertRaisesRegex(errors.ParseError, "header token type: 0x13"):
            test_file._ReadRecord(io.BytesIO(record[-7:]), 0)

        # The format version is stored after the token type and record size.
        corrupted_record = record[:5] + b"\x0a" + record[6:]
        with self.assertRaisesRegex(errors.ParseError, "version type: 10"):
            test_file._ReadRecord(io.BytesIO(corrupted_record), 0)

        corrupted_record = b"".join(
            [record[:1], struct.pack(">I", record_size + 1), record[5:]]
        )
        with self.assertRaisesRegex(errors.ParseError, "Mismatch of event record"):
            test_file._ReadRecord(io.BytesIO(corrupted_record), 0)

    def testReadTokenWithoutToken(self):
        """Tests the _ReadToken function when no token is mapped."""

        class TestTokenMap(data_format_test.ErrorDataTypeMap):
            """Data type map that maps no token."""

            def GetSizeHint(self, **unused_kwargs):
                """Retrieves a hint about the size.

                Returns:
                  int: hint of the number of bytes needed.
                """
                return 1

            def MapByteStream(
                self, byte_stream, **unused_kwargs
            ):  # pylint: disable=redundant-returns-doc
                """Maps the data type on a byte stream.

                Args:
                  byte_stream (bytes): byte stream.

                Returns:
                  object: mapped value, which is always None.
                """
                return None

        class TestBSMFile(bsm.BSMEventAuditingFile):
            """BSM event auditing file that maps no token."""

            def _GetDataTypeMap(self, name):
                """Retrieves a data type map.

                Args:
                  name (str): name of the data type as defined by the format definition.

                Returns:
                  dtfabric.DataTypeMap: data type map.
                """
                if name == "bsm_token":
                    return TestTokenMap(None)

                return super()._GetDataTypeMap(name)

        with self.assertRaisesRegex(errors.ParseError, "token type: 20"):
            TestBSMFile()._ReadToken(io.BytesIO(b"\x14"), 0)


if __name__ == "__main__":
    unittest.main()
