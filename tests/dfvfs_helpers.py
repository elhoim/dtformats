"""Tests for the dfVFS helpers."""

import argparse
import os
import pathlib
import struct
import tempfile
import unittest

try:
    from dfvfs.lib import definitions as dfvfs_definitions
    from dfvfs.path import factory as path_spec_factory
except ImportError:
    dfvfs_definitions = None
    path_spec_factory = None

try:
    from dtformats import dfvfs_helpers
except ImportError:
    dfvfs_helpers = None

from tests import test_lib


@unittest.skipIf(dfvfs_helpers is None, "missing dfVFS support")
class DFVFSFileSystemHelperTest(test_lib.BaseTestCase):
    """dfVFS file system helper tests."""

    def testBasenamePath(self):
        """Tests the BasenamePath function."""
        test_file_path = self._GetTestFilePath(["utmp-linux_libc6"])
        self._SkipIfPathNotExists(test_file_path)

        test_helper = dfvfs_helpers.DFVFSFileSystemHelper(None)

        path_spec = path_spec_factory.Factory.NewPathSpec(
            dfvfs_definitions.TYPE_INDICATOR_OS, location=test_file_path
        )
        test_helper.OpenFileSystem(path_spec)

        basename = test_helper.BasenamePath(test_file_path)
        self.assertEqual(basename, "utmp-linux_libc6")

    def testCheckFileExistsByPath(self):
        """Tests the CheckFileExistsByPath function."""
        test_file_path = self._GetTestFilePath(["utmp-linux_libc6"])
        self._SkipIfPathNotExists(test_file_path)

        test_helper = dfvfs_helpers.DFVFSFileSystemHelper(None)

        path_spec = path_spec_factory.Factory.NewPathSpec(
            dfvfs_definitions.TYPE_INDICATOR_OS, location=test_file_path
        )
        test_helper.OpenFileSystem(path_spec)

        result = test_helper.CheckFileExistsByPath(test_file_path)
        self.assertTrue(result)

    def testDirnamePath(self):
        """Tests the DirnamePath function."""
        test_file_path = self._GetTestFilePath(["utmp-linux_libc6"])
        self._SkipIfPathNotExists(test_file_path)

        test_helper = dfvfs_helpers.DFVFSFileSystemHelper(None)

        path_spec = path_spec_factory.Factory.NewPathSpec(
            dfvfs_definitions.TYPE_INDICATOR_OS, location=test_file_path
        )
        test_helper.OpenFileSystem(path_spec)

        dirname = test_helper.DirnamePath(test_file_path)
        self.assertEqual(dirname, self._TEST_DATA_PATH)

    def testGetFileSizeByPath(self):
        """Tests the GetFileSizeByPath function."""
        test_file_path = self._GetTestFilePath(["utmp-linux_libc6"])
        self._SkipIfPathNotExists(test_file_path)

        test_helper = dfvfs_helpers.DFVFSFileSystemHelper(None)

        path_spec = path_spec_factory.Factory.NewPathSpec(
            dfvfs_definitions.TYPE_INDICATOR_OS, location=test_file_path
        )
        test_helper.OpenFileSystem(path_spec)

        file_size = test_helper.GetFileSizeByPath(test_file_path)
        self.assertEqual(file_size, 5376)

    def testJoinPath(self):
        """Tests the JoinPath function."""
        test_file_path = self._GetTestFilePath(["utmp-linux_libc6"])
        self._SkipIfPathNotExists(test_file_path)

        test_helper = dfvfs_helpers.DFVFSFileSystemHelper(None)

        path_spec = path_spec_factory.Factory.NewPathSpec(
            dfvfs_definitions.TYPE_INDICATOR_OS, location=test_file_path
        )
        test_helper.OpenFileSystem(path_spec)

        path_segments = os.path.split(test_file_path)

        path = test_helper.JoinPath(path_segments)
        self.assertEqual(path, test_file_path)

    def testListDirectory(self):
        """Tests the ListDirectory function."""
        test_file_path = self._GetTestFilePath(["unified_logging"])
        self._SkipIfPathNotExists(test_file_path)

        test_helper = dfvfs_helpers.DFVFSFileSystemHelper(None)

        path_spec = path_spec_factory.Factory.NewPathSpec(
            dfvfs_definitions.TYPE_INDICATOR_OS, location=test_file_path
        )
        test_helper.OpenFileSystem(path_spec)

        expected_directory_entries = [
            "0000000000000030.tracev3",
            "0000000000000f85.tracev3",
            "timesync",
            "uuidtext",
        ]

        directory_entries = sorted(test_helper.ListDirectory(test_file_path))
        self.assertEqual(directory_entries, expected_directory_entries)

    def testOpenFileByPath(self):
        """Tests the OpenFileByPath function."""
        test_file_path = self._GetTestFilePath(["utmp-linux_libc6"])
        self._SkipIfPathNotExists(test_file_path)

        test_helper = dfvfs_helpers.DFVFSFileSystemHelper(None)

        path_spec = path_spec_factory.Factory.NewPathSpec(
            dfvfs_definitions.TYPE_INDICATOR_OS, location=test_file_path
        )
        test_helper.OpenFileSystem(path_spec)

        file_object = test_helper.OpenFileByPath(test_file_path)
        self.assertIsNotNone(file_object)

        file_object.close()

    def testSplitPath(self):
        """Tests the SplitPath function."""
        test_file_path = self._GetTestFilePath(["utmp-linux_libc6"])
        self._SkipIfPathNotExists(test_file_path)

        test_helper = dfvfs_helpers.DFVFSFileSystemHelper(None)

        path_spec = path_spec_factory.Factory.NewPathSpec(
            dfvfs_definitions.TYPE_INDICATOR_OS, location=test_file_path
        )
        test_helper.OpenFileSystem(path_spec)

        expected_path_segments = list(pathlib.Path(test_file_path).parts)
        expected_path_segments.pop(0)

        path_segments = test_helper.SplitPath(test_file_path)
        self.assertEqual(path_segments, expected_path_segments)


@unittest.skipIf(dfvfs_helpers is None, "missing dfVFS support")
class DFVFSCommandLineTest(test_lib.BaseTestCase):
    """dfVFS command line helper function tests."""

    _BACK_END_NAMES = (
        "PREFERRED_APM_BACK_END",
        "PREFERRED_EXT_BACK_END",
        "PREFERRED_FAT_BACK_END",
        "PREFERRED_GPT_BACK_END",
        "PREFERRED_HFS_BACK_END",
        "PREFERRED_NTFS_BACK_END",
    )

    def setUp(self):
        """Makes preparations before running an individual test."""
        # Preserve the global dfVFS back-end preferences.
        for name in self._BACK_END_NAMES:
            value = getattr(dfvfs_definitions, name)
            self.addCleanup(setattr, dfvfs_definitions, name, value)

    def _GetBackEnds(self):
        """Retrieves the preferred back-ends.

        Returns:
          list[str]: preferred back-ends, in the order of _BACK_END_NAMES.
        """
        return [getattr(dfvfs_definitions, name) for name in self._BACK_END_NAMES]

    def _ParseArguments(self, arguments):
        """Parses command line arguments.

        Args:
          arguments (list[str]): command line arguments.

        Returns:
          argparse.Namespace: options.
        """
        # Without abbreviations every option name has to be defined.
        argument_parser = argparse.ArgumentParser(allow_abbrev=False)
        dfvfs_helpers.AddDFVFSCLIArguments(argument_parser)
        return argument_parser.parse_args(arguments)

    def testSetDFVFSBackEnd(self):
        """Tests the SetDFVFSBackEnd function."""
        for index, back_end in enumerate(("APM", "EXT", "FAT", "GPT", "HFS", "NTFS")):
            for name in self._BACK_END_NAMES:
                setattr(dfvfs_definitions, name, None)

            dfvfs_helpers.SetDFVFSBackEnd(back_end)

            expected_back_ends = [None] * len(self._BACK_END_NAMES)
            expected_back_ends[index] = getattr(
                dfvfs_definitions, f"TYPE_INDICATOR_{back_end:s}"
            )
            self.assertEqual(self._GetBackEnds(), expected_back_ends)

        dfvfs_helpers.SetDFVFSBackEnd("TSK")

        expected_back_ends = [dfvfs_definitions.TYPE_INDICATOR_TSK] * 6
        expected_back_ends[3] = dfvfs_definitions.TYPE_INDICATOR_TSK_PARTITION
        self.assertEqual(self._GetBackEnds(), expected_back_ends)

        dfvfs_helpers.SetDFVFSBackEnd(None)
        self.assertEqual(self._GetBackEnds(), expected_back_ends)

    def testAddDFVFSCLIArguments(self):
        """Tests the AddDFVFSCLIArguments function."""
        options = self._ParseArguments([])
        self.assertEqual(
            vars(options),
            {
                "back_end": None,
                "image": None,
                "partitions": None,
                "snapshots": None,
                "volumes": None,
            },
        )

        options = self._ParseArguments(
            [
                "--back-end",
                "TSK",
                "--image",
                "image.raw",
                "--partition",
                "1",
                "--snapshot",
                "2",
                "--volume",
                "3",
            ]
        )
        self.assertEqual(
            vars(options),
            {
                "back_end": "TSK",
                "image": "image.raw",
                "partitions": "1",
                "snapshots": "2",
                "volumes": "3",
            },
        )

    def testParseDFVFSCLIArguments(self):
        """Tests the ParseDFVFSCLIArguments function."""
        test_path = self._GetTestFilePath(["utmp-linux_libc6"])
        self._SkipIfPathNotExists(test_path)

        for arguments in ([], ["--snapshots", "none"]):
            options = self._ParseArguments(["--image", test_path] + arguments)
            file_system_helper = dfvfs_helpers.ParseDFVFSCLIArguments(options)

            self.assertIsNotNone(file_system_helper)
            self.assertEqual(file_system_helper.GetFileSizeByPath(test_path), 5376)

    def testParseDFVFSCLIArgumentsWithoutFileSystem(self):
        """Tests the ParseDFVFSCLIArguments function without a file system."""
        # A master boot record with a single partition that contains no data.
        data = bytearray(16384)
        data[446:462] = struct.pack("<B3sB3sII", 0, b"", 0x83, b"", 1, 8)
        data[510:512] = b"\x55\xaa"

        # dfVFS caches open files, which blocks removal on Windows.
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp_directory:
            path = os.path.join(temp_directory, "image.raw")
            with open(path, "wb") as file_object:
                file_object.write(data)

            options = self._ParseArguments(["--image", path])
            self.assertIsNone(dfvfs_helpers.ParseDFVFSCLIArguments(options))

    def testMissingFileEntry(self):
        """Tests the helper functions with a path that does not exist."""
        test_path = self._GetTestFilePath(["utmp-linux_libc6"])
        self._SkipIfPathNotExists(test_path)

        test_helper = dfvfs_helpers.DFVFSFileSystemHelper(None)
        path_spec = path_spec_factory.Factory.NewPathSpec(
            dfvfs_definitions.TYPE_INDICATOR_OS, location=test_path
        )
        test_helper.OpenFileSystem(path_spec)

        missing_path = self._GetTestFilePath(["does-not-exist"])
        self.assertFalse(test_helper.CheckFileExistsByPath(missing_path))
        self.assertIsNone(test_helper.GetFileSizeByPath(missing_path))
        self.assertEqual(list(test_helper.ListDirectory(missing_path)), [])


if __name__ == "__main__":
    unittest.main()
