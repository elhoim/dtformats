"""Tests for the shell property keys."""

import unittest

from dtformats import shell_property_keys

from tests import test_lib


class ShellPropertyKeysTest(test_lib.BaseTestCase):
    """Shell property keys tests."""

    def testShellPropertyKeys(self):
        """Tests the SHELL_PROPERTY_KEYS constant."""
        property_key = "{b725f130-47ef-101a-a5f1-02608c9eebac}/10"
        self.assertEqual(
            shell_property_keys.SHELL_PROPERTY_KEYS.get(property_key),
            "PKEY_DisplayName",
        )


if __name__ == "__main__":
    unittest.main()
