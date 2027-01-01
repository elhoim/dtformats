"""Tests for MacOS keychain database files."""

import io
import struct
import unittest

from dtformats import errors
from dtformats import keychain

from tests import test_lib


class KeychainDatabaseFileTest(test_lib.BaseTestCase):
    """MacOS keychain database file tests."""

    # pylint: disable=protected-access

    # TODO: add test for tables property

    # TODO: add test for _DebugPrintTablesArray
    # TODO: add test for _DebugPrintTableHeader

    def testReadFileHeader(self):
        """Tests the _ReadFileHeader function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = keychain.KeychainDatabaseFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(["login.keychain"])
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            test_file._ReadFileHeader(file_object)

    # TODO: add test for _ReadRecord
    # TODO: add test for _ReadRecordHeader
    # TODO: add test for _ReadTablesArray
    # TODO: add test for _ReadTable
    # TODO: add test for _ReadTableHeader

    def testReadFileObject(self):
        """Tests the ReadFileObject function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = keychain.KeychainDatabaseFile(
            debug=True, output_writer=output_writer
        )

        test_file_path = self._GetTestFilePath(["login.keychain"])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)


class KeychainDatabaseRecordTest(test_lib.BaseTestCase):
    """MacOS keychain database record tests."""

    # pylint: disable=protected-access

    def _CreateRecord(self, offsets, values_data=b"", data_size=None):
        """Creates record data.

        Args:
          offsets (list[int]): attribute value offsets.
          values_data (Optional[bytes]): data that follows the offsets.
          data_size (Optional[int]): data size stored in the record header, where
              None represents the actual size.

        Returns:
          bytes: record data.
        """
        if data_size is None:
            data_size = 24 + (4 * len(offsets)) + len(values_data)

        record_header = struct.pack(">IIIIII", data_size, 0, 0, 0, 0, 0)
        offsets_data = struct.pack(f">{len(offsets):d}I", *offsets)
        return record_header + offsets_data + values_data

    def _CreateTables(self, *record_types):
        """Creates tables.

        Args:
          record_types (list[int]): relation identifiers of the tables.

        Returns:
          dict[int, KeychainDatabaseTable]: tables per relation identifier.
        """
        return {
            record_type: keychain.KeychainDatabaseTable()
            for record_type in record_types
        }

    def testTables(self):
        """Tests the tables property."""
        test_file = keychain.KeychainDatabaseFile()

        self.assertEqual(list(test_file.tables), [])

    def testFormatIntegerAsRecordValueWithNone(self):
        """Tests the _FormatIntegerAsRecordValue function with None."""
        test_file = keychain.KeychainDatabaseFile()

        self.assertEqual(test_file._FormatIntegerAsRecordValue(None), "NULL")

    def testReadAttributeValueDateTimeWithoutOffset(self):
        """Tests the _ReadAttributeValueDateTime function without an offset."""
        test_file = keychain.KeychainDatabaseFile()

        value = test_file._ReadAttributeValueDateTime(b"", 0, 0, 0, "date and time")
        self.assertIsNone(value)

    def testReadRecord(self):
        """Tests the _ReadRecord function."""
        test_file = keychain.KeychainDatabaseFile()
        tables = self._CreateTables(5)

        column = keychain.KeychainDatabaseColumn()
        column.attribute_data_type = 99
        column.attribute_name = "unsupported"
        tables[5].columns.append(column)

        data = self._CreateRecord([0])
        test_file._ReadRecord(tables, io.BytesIO(data), 0, 5)

        self.assertEqual(list(tables[5].records), [{"unsupported": None}])

        with self.assertRaisesRegex(errors.ParseError, "identifier: 0x00000006"):
            test_file._ReadRecord(tables, io.BytesIO(data), 0, 6)

    def testReadRecordSchemaAttributes(self):
        """Tests the _ReadRecordSchemaAttributes function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = keychain.KeychainDatabaseFile(
            debug=True, output_writer=output_writer
        )
        tables = self._CreateTables(2, 5)

        # The relation identifier and an attribute identifier of 4 characters.
        values_data = struct.pack(">I4s", 5, b"desc")
        data = self._CreateRecord([0x31, 0x35, 0, 0, 0, 0], values_data)
        test_file._ReadRecordSchemaAttributes(tables, io.BytesIO(data), 0)

        self.assertEqual(tables[5].columns[0].attribute_name, "desc")
        self.assertIsNone(tables[5].columns[0].attribute_data_type)
        self.assertEqual(tables[2].records[0]["RelationID"], 5)

        output = "".join(output_writer.output)
        self.assertRegex(output, "Attribute name data type\t+: NULL")
        self.assertRegex(output, "Attribute data type\t+: NULL")

        with self.assertRaisesRegex(errors.ParseError, "identifier: 0x00000005"):
            test_file._ReadRecordSchemaAttributes(
                self._CreateTables(2), io.BytesIO(data), 0
            )

        with self.assertRaisesRegex(errors.ParseError, "SCHEMA_ATTRIBUTES"):
            test_file._ReadRecordSchemaAttributes(
                self._CreateTables(5), io.BytesIO(data), 0
            )

    def testReadRecordSchemaIndexes(self):
        """Tests the _ReadRecordSchemaIndexes function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = keychain.KeychainDatabaseFile(
            debug=True, output_writer=output_writer
        )
        offsets = [0x2D, 0x31, 0x35, 0x39, 0x3D]
        values_data = struct.pack(">IIIII", 5, 1, 2, 3, 4) + b"tail"
        data = self._CreateRecord(offsets, values_data)

        tables = self._CreateTables(1, 5)
        test_file._ReadRecordSchemaIndexes(tables, io.BytesIO(data), 0)

        self.assertEqual(tables[1].records[0]["IndexID"], 1)
        self.assertEqual(tables[1].records[0]["IndexedDataLocation"], 4)
        self.assertIn("Record trailing data", "".join(output_writer.output))

        with self.assertRaisesRegex(errors.ParseError, "not defined"):
            test_file._ReadRecordSchemaIndexes(
                self._CreateTables(1), io.BytesIO(data), 0
            )

        with self.assertRaisesRegex(errors.ParseError, "Missing CSSM_DL_DB_SCHEMA_IN"):
            test_file._ReadRecordSchemaIndexes(
                self._CreateTables(5), io.BytesIO(data), 0
            )

        data = self._CreateRecord([0x2D, 0x31, 0x35, 0x39, 0x3E], values_data)
        with self.assertRaisesRegex(errors.ParseError, "value offsets"):
            test_file._ReadRecordSchemaIndexes(tables, io.BytesIO(data), 0)

    def testReadRecordSchemaInformation(self):
        """Tests the _ReadRecordSchemaInformation function."""
        test_file = keychain.KeychainDatabaseFile()
        values_data = struct.pack(">II4s", 5, 4, b"name")
        data = self._CreateRecord([0x21, 0x25], values_data)

        with self.assertRaisesRegex(errors.ParseError, "SCHEMA_INFO"):
            test_file._ReadRecordSchemaInformation({}, io.BytesIO(data), 0)

        data = self._CreateRecord([0x21, 0x29], values_data)
        with self.assertRaisesRegex(errors.ParseError, "value offsets"):
            test_file._ReadRecordSchemaInformation({}, io.BytesIO(data), 0)


if __name__ == "__main__":
    unittest.main()
