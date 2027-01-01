"""Tests for output writers."""

import contextlib
import io
import unittest

from dtformats import output_writers

from tests import test_lib


class StdoutWriterTest(test_lib.BaseTestCase):
    """Stdout output writer tests."""

    def testClose(self):
        """Tests the Close function."""
        test_writer = output_writers.StdoutWriter()

        test_writer.Close()

    def testOpen(self):
        """Tests the Open function."""
        test_writer = output_writers.StdoutWriter()

        test_writer.Open()

    def testWriteText(self):
        """Tests the WriteText function."""
        test_writer = output_writers.StdoutWriter()

        test_writer.WriteText("")

    def testWriteValue(self):
        """Tests the WriteValue function."""
        test_writer = output_writers.StdoutWriter()

        with contextlib.redirect_stdout(io.StringIO()) as output:
            test_writer.WriteValue("Description", "value")
            test_writer.WriteValue("\tName", 1)

        self.assertEqual(
            output.getvalue(),
            "Description\t\t\t\t\t\t\t\t: value\n\tName\t\t\t\t\t\t\t\t: 1\n",
        )


if __name__ == "__main__":
    unittest.main()
