"""Tests for the function decorators."""

import unittest
import warnings

from dtformats import decorators

from tests import test_lib


class DeprecatedTest(test_lib.BaseTestCase):
    """Deprecated decorator tests."""

    def testDeprecated(self):
        """Tests the deprecated function."""

        @decorators.deprecated
        def TestFunction(value, other=1):
            """Test function."""
            return value + other

        self.assertEqual(TestFunction.__name__, "TestFunction")
        self.assertEqual(TestFunction.__doc__, "Test function.")

        with warnings.catch_warnings(record=True) as caught_warnings:
            result = TestFunction(2, other=3)

        self.assertEqual(result, 5)
        self.assertEqual(len(caught_warnings), 1)
        self.assertEqual(caught_warnings[0].category, DeprecationWarning)
        self.assertEqual(
            str(caught_warnings[0].message),
            "Call to deprecated function: TestFunction.",
        )


if __name__ == "__main__":
    unittest.main()
