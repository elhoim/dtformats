"""Tests for Windows AMCache (AMCache.hve) files."""

import io
import unittest

from dtformats import amcache
from dtformats import errors

from tests import test_lib


class WindowsAMCacheFileTest(test_lib.BaseTestCase):
    """Windows AMCache (AMCache.hve) file tests."""

    # pylint: disable=protected-access

    # TODO: add test for _ReadFileKey
    # TODO: add test for _ReadFileReferenceKey

    def testReadFileObject(self):
        """Tests the ReadFileObject function."""
        test_file_path = self._GetTestFilePath(["Amcache.hve"])
        self._SkipIfPathNotExists(test_file_path)

        output_writer = test_lib.TestOutputWriter()
        test_file = amcache.WindowsAMCacheFile(debug=True, output_writer=output_writer)

        test_file.Open(test_file_path)


class TestRegistryKey:
    """Registry key for testing.

    Attributes:
      name (str): name of the key.
      sub_keys (list[TestRegistryKey]): sub keys.
      values (list[TestRegistryValue]): values.
    """

    def __init__(self, name, sub_keys=None, values=None):
        """Initializes a Registry key for testing.

        Args:
          name (str): name of the key.
          sub_keys (Optional[list[TestRegistryKey]]): sub keys.
          values (Optional[list[TestRegistryValue]]): values.
        """
        super().__init__()
        self.name = name
        self.sub_keys = sub_keys or []
        self.values = values or []


class TestRegistryValue:
    """Registry value for testing.

    Attributes:
      data (bytes): value data.
      name (str): name of the value.
      type (int): value type.
    """

    def __init__(self, name, value_type, value_data):
        """Initializes a Registry value for testing.

        Args:
          name (str): name of the value.
          value_type (int): value type.
          value_data (object): value data, where an exception is raised on read.
        """
        super().__init__()
        self._value_data = value_data
        self.data = value_data
        self.name = name
        self.type = value_type

    def _GetData(self):
        """Retrieves the value data or raises it if it is an exception.

        Returns:
          object: value data.

        Raises:
          Exception: if the value data is an exception.
        """
        if isinstance(self._value_data, Exception):
            raise self._value_data

        return self._value_data

    # The following methods are part of the pyregf value interface.
    # pylint: disable=invalid-name

    def get_data_as_integer(self):
        """Retrieves the data as an integer.

        Returns:
          int: value data.
        """
        return self._GetData()

    def get_data_as_multi_string(self):
        """Retrieves the data as a multi string.

        Returns:
          iterator[str]: strings.
        """
        return iter(self._GetData())

    def get_data_as_string(self):
        """Retrieves the data as a string.

        Returns:
          str: value data.
        """
        return self._GetData()


class WindowsAMCacheFileKeyTest(test_lib.BaseTestCase):
    """Windows AMCache file key reading tests."""

    # pylint: disable=protected-access

    def _CreateTestFile(self):
        """Creates a test file with debug output.

        Returns:
          tuple[amcache.WindowsAMCacheFile, test_lib.TestOutputWriter]: test file
              and output writer.
        """
        output_writer = test_lib.TestOutputWriter()
        test_file = amcache.WindowsAMCacheFile(debug=True, output_writer=output_writer)
        return test_file, output_writer

    def testGetValueDataAsObject(self):
        """Tests the _GetValueDataAsObject function."""
        test_file = amcache.WindowsAMCacheFile()

        for value_type, value_data in (
            (1, "text"),
            (4, 5),
            (7, ["a", "b"]),
            (3, b"\x01"),
        ):
            value = TestRegistryValue("name", value_type, value_data)
            self.assertEqual(test_file._GetValueDataAsObject(value), value_data)

        for exception in (OSError("bad data"), OverflowError("too large")):
            value = TestRegistryValue("name", 4, exception)
            with self.assertRaisesRegex(errors.ParseError, "value: name"):
                test_file._GetValueDataAsObject(value)

    def testReadFileReferenceKey(self):
        """Tests the _ReadFileReferenceKey function."""
        test_file, output_writer = self._CreateTestFile()

        values = [
            TestRegistryValue("d", 4, 0x00060002),
            TestRegistryValue("f", 4, 0),
            TestRegistryValue("11", 11, 0),
            TestRegistryValue("unknown", 1, "text"),
        ]
        key = TestRegistryKey("200001f", values=values)
        test_file._ReadFileReferenceKey(key)

        output = "".join(output_writer.output)
        self.assertIn("File: 200001f (31-2)\n", output)
        self.assertIn(": 6.2\n", output)
        self.assertEqual(output.count("Not set (0)"), 2)
        self.assertIn("unknown", output)

        output_writer.output = []
        test_file._ReadFileReferenceKey(TestRegistryKey("abcdef"))
        self.assertIn("File: abcdef\n", "".join(output_writer.output))

    def testReadProgramKey(self):
        """Tests the _ReadProgramKey function."""
        test_file, output_writer = self._CreateTestFile()

        values = [
            TestRegistryValue("Files", 7, ["first", "second"]),
            TestRegistryValue("a", 4, 0),
            TestRegistryValue("0", 1, "program name"),
        ]
        test_file._ReadProgramKey(TestRegistryKey("key", values=values))

        output = "".join(output_writer.output)
        self.assertIn("Program: key\n", output)
        self.assertIn(": first\n", output)
        self.assertIn(": second\n", output)
        self.assertIn("Not set (0)", output)
        self.assertIn(": program name\n", output)

    def testReadInventoryKeys(self):
        """Tests the _ReadInventoryApplication(File)Key functions."""
        test_file, output_writer = self._CreateTestFile()

        values = [TestRegistryValue("Name", 1, "application")]
        key = TestRegistryKey(
            "Inventory", sub_keys=[TestRegistryKey("sub", values=values)]
        )
        test_file._ReadInventoryApplicationKey(key)
        test_file._ReadInventoryApplicationFileKey(key)

        output = "".join(output_writer.output)
        self.assertIn("Application: sub\n", output)
        self.assertIn("Application File: sub\n", output)
        self.assertEqual(output.count(": application\n"), 2)

    def testReadFileObjectWithUnsupportedRootKey(self):
        """Tests the ReadFileObject function with an unsupported root key."""

        class TestAMCacheFile(amcache.WindowsAMCacheFile):
            """AMCache file that supports no root key."""

            _ROOT_KEY_NAMES = frozenset()

        test_file_path = self._GetTestFilePath(["Amcache.hve"])
        self._SkipIfPathNotExists(test_file_path)

        output_writer = test_lib.TestOutputWriter()
        test_file = TestAMCacheFile(debug=True, output_writer=output_writer)

        with open(test_file_path, "rb") as file_object:
            data = file_object.read()

        test_file.ReadFileObject(io.BytesIO(data))

        self.assertEqual(output_writer.output, [])


if __name__ == "__main__":
    unittest.main()
