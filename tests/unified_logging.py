"""Tests for Apple Unified Logging and Activity Tracing files."""

import collections
import contextlib
import io
import os
import struct
import tempfile
import unittest
import uuid

import lz4.block

from dtfabric.runtime import fabric as dtfabric_fabric

from dtformats import errors
from dtformats import unified_logging

from tests import test_lib


class FormatStringOperatorTest(test_lib.BaseTestCase):
    """Format string operator tests."""

    def testGetPythonFormatString(self):
        """Tests the GetPythonFormatString function."""
        format_string_operator = unified_logging.FormatStringOperator(specifier="a")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:f}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="A")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:f}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="c")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:c}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="C")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:c}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="d")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:d}")

        format_string_operator = unified_logging.FormatStringOperator(
            flags="-", specifier="d", width="5"
        )

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:<5d}")

        format_string_operator = unified_logging.FormatStringOperator(
            precision=".3", specifier="d", width="3"
        )

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:03d}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="D")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:d}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="e")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:e}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="E")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:E}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="f")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:f}")

        format_string_operator = unified_logging.FormatStringOperator(
            precision=".", specifier="f"
        )

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:.0f}")

        format_string_operator = unified_logging.FormatStringOperator(
            precision=".2", specifier="f"
        )

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:.2f}")

        format_string_operator = unified_logging.FormatStringOperator(
            precision=".*", specifier="f"
        )

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:f}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="F")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:F}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="g")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:g}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="G")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:G}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="i")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:d}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="o")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:o}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="O")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:o}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="p")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "0x{0:x}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="P")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:s}")

        format_string_operator = unified_logging.FormatStringOperator(
            precision=".16", specifier="P"
        )

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:s}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="s")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:s}")

        format_string_operator = unified_logging.FormatStringOperator(
            specifier="s", width="6"
        )

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:>6s}")

        format_string_operator = unified_logging.FormatStringOperator(
            flags="-", specifier="s", width="6"
        )

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:<6s}")

        format_string_operator = unified_logging.FormatStringOperator(
            specifier="s", width="6"
        )

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:>6s}")

        format_string_operator = unified_logging.FormatStringOperator(
            precision=".", specifier="s"
        )

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:s}")

        format_string_operator = unified_logging.FormatStringOperator(
            precision=".0", specifier="s"
        )

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:s}")

        format_string_operator = unified_logging.FormatStringOperator(
            precision=".16", specifier="s"
        )

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:.16s}")

        format_string_operator = unified_logging.FormatStringOperator(
            precision=".*", specifier="s"
        )

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:s}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="S")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:s}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="u")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:d}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="U")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:d}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="x")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:x}")

        format_string_operator = unified_logging.FormatStringOperator(
            flags="#", specifier="x"
        )

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:#x}")

        format_string_operator = unified_logging.FormatStringOperator(
            flags="0", specifier="x", width="2"
        )

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:02x}")

        format_string_operator = unified_logging.FormatStringOperator(
            precision=".2", specifier="x", width="2"
        )

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:2x}")

        format_string_operator = unified_logging.FormatStringOperator(specifier="X")

        format_string = format_string_operator.GetPythonFormatString()
        self.assertEqual(format_string, "{0:X}")


class StringFormatterTest(test_lib.BaseTestCase):
    """String formatter tests."""

    # pylint: disable=protected-access

    def testParseFormatString(self):
        """Tests the ParseFormatString function."""
        test_formatter = unified_logging.StringFormatter()

        test_formatter.ParseFormatString(None)
        self.assertEqual(test_formatter._decoders, [])
        self.assertIsNone(test_formatter._format_string)
        self.assertEqual(len(test_formatter._operators), 0)

        test_formatter.ParseFormatString("text")
        self.assertEqual(test_formatter._decoders, [])
        self.assertEqual(test_formatter._format_string, "text")
        self.assertEqual(len(test_formatter._operators), 0)

        test_formatter.ParseFormatString("{text}")
        self.assertEqual(test_formatter._decoders, [])
        self.assertEqual(test_formatter._format_string, "{text}")
        self.assertEqual(len(test_formatter._operators), 0)

        test_formatter.ParseFormatString("%%")
        self.assertEqual(test_formatter._decoders, [])
        self.assertEqual(test_formatter._format_string, "%")
        self.assertEqual(len(test_formatter._operators), 0)

        test_formatter.ParseFormatString("%c")
        self.assertEqual(test_formatter._decoders, [["internal:u"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%d")
        self.assertEqual(test_formatter._decoders, [["internal:i"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%3.3d")
        self.assertEqual(test_formatter._decoders, [["internal:i"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("{text: %d}")
        self.assertEqual(test_formatter._decoders, [["internal:i"]])
        self.assertEqual(test_formatter._format_string, "{{text: {0:s}}}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString(
            (
                "%{public,signpost.telemetry:number1,"
                "name=SOSSignpostNameSOSCCEnsurePeerRegistration}d"
            )
        )
        self.assertEqual(test_formatter._decoders, [["signpost.telemetry:number1"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%D")
        self.assertEqual(test_formatter._decoders, [["internal:i"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%i")
        self.assertEqual(test_formatter._decoders, [["internal:i"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%o")
        self.assertEqual(test_formatter._decoders, [["internal:u"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%O")
        self.assertEqual(test_formatter._decoders, [["internal:u"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%p")
        self.assertEqual(test_formatter._decoders, [["internal:u"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%u")
        self.assertEqual(test_formatter._decoders, [["internal:u"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%{signpost.description:attribute,public}llu")
        self.assertEqual(test_formatter._decoders, [["signpost.description:attribute"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%U")
        self.assertEqual(test_formatter._decoders, [["internal:u"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%x")
        self.assertEqual(test_formatter._decoders, [["internal:u"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%#llx")
        self.assertEqual(test_formatter._decoders, [["internal:u"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("0x%lx")
        self.assertEqual(test_formatter._decoders, [["internal:u"]])
        self.assertEqual(test_formatter._format_string, "0x{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("0x%2.2x")
        self.assertEqual(test_formatter._decoders, [["internal:u"]])
        self.assertEqual(test_formatter._format_string, "0x{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("0x%02x")
        self.assertEqual(test_formatter._decoders, [["internal:u"]])
        self.assertEqual(test_formatter._format_string, "0x{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%X")
        self.assertEqual(test_formatter._decoders, [["internal:u"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%e")
        self.assertEqual(test_formatter._decoders, [["internal:f"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%E")
        self.assertEqual(test_formatter._decoders, [["internal:f"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%f")
        self.assertEqual(test_formatter._decoders, [["internal:f"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%.f")
        self.assertEqual(test_formatter._decoders, [["internal:f"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%{signpost.telemetry:number2,public}.2f")
        self.assertEqual(test_formatter._decoders, [["signpost.telemetry:number2"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%F")
        self.assertEqual(test_formatter._decoders, [["internal:f"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%g")
        self.assertEqual(test_formatter._decoders, [["internal:f"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%G")
        self.assertEqual(test_formatter._decoders, [["internal:f"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%s")
        self.assertEqual(test_formatter._decoders, [["internal:s"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%-6s")
        self.assertEqual(test_formatter._decoders, [["internal:s"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%.*s")
        self.assertEqual(test_formatter._decoders, [["internal:s"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%{public}s")
        self.assertEqual(test_formatter._decoders, [["internal:s"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%{public}@")
        self.assertEqual(test_formatter._decoders, [["internal:s"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%@")
        self.assertEqual(test_formatter._decoders, [["internal:s"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%m")
        self.assertEqual(test_formatter._decoders, [["internal:m"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%.16P")
        self.assertEqual(test_formatter._decoders, [["internal:s"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%{public,uuid_t}.16P")
        self.assertEqual(test_formatter._decoders, [["uuid_t"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%32s:%-5d")
        self.assertEqual(test_formatter._decoders, [["internal:s"], ["internal:i"]])
        self.assertEqual(test_formatter._format_string, "{0:s}:{1:s}")
        self.assertEqual(len(test_formatter._operators), 2)

        format_string = test_formatter._operators[0].GetPythonFormatString()
        self.assertEqual(format_string, "{0:>32s}")

        format_string = test_formatter._operators[1].GetPythonFormatString()
        self.assertEqual(format_string, "{0:<5d}")

        test_formatter.ParseFormatString('"msg%{public}.0s"')
        self.assertEqual(test_formatter._decoders, [["internal:s"]])
        self.assertEqual(test_formatter._format_string, '"msg{0:s}"')
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString("%{public, location:escape_only}s")
        self.assertEqual(test_formatter._decoders, [["location:escape_only"]])
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString(
            "%{private, mask.hash, mdnsresponder:ip_addr}.20P"
        )
        self.assertEqual(
            test_formatter._decoders, [["mask.hash", "mdnsresponder:ip_addr"]]
        )
        self.assertEqual(test_formatter._format_string, "{0:s}")
        self.assertEqual(len(test_formatter._operators), 1)

        test_formatter.ParseFormatString(
            (
                "Transform Manager cache hits: %d / %ld (%.2f%%). Size = %zu entries "
                "(events), %zu transforms, %zu bytes"
            )
        )
        self.assertEqual(
            test_formatter._decoders,
            [
                ["internal:i"],
                ["internal:i"],
                ["internal:f"],
                ["internal:u"],
                ["internal:u"],
                ["internal:u"],
            ],
        )
        self.assertEqual(
            test_formatter._format_string,
            (
                "Transform Manager cache hits: {0:s} / {1:s} ({2:s}%). Size = {3:s} "
                "entries (events), {4:s} transforms, {5:s} bytes"
            ),
        )
        self.assertEqual(len(test_formatter._operators), 6)

        test_formatter.ParseFormatString(
            (
                "#%08x [%s] resolveDNSRecords -> public addresses: [%ld]%{private}@, "
                "favored servers: [%ld]%@, validityInterval %.f"
            )
        )
        self.assertEqual(
            test_formatter._decoders,
            [
                ["internal:u"],
                ["internal:s"],
                ["internal:i"],
                ["internal:s"],
                ["internal:i"],
                ["internal:s"],
                ["internal:f"],
            ],
        )
        self.assertEqual(
            test_formatter._format_string,
            (
                "#{0:s} [{1:s}] resolveDNSRecords -> public addresses: [{2:s}]{3:s}, "
                "favored servers: [{4:s}]{5:s}, validityInterval {6:s}"
            ),
        )
        self.assertEqual(len(test_formatter._operators), 7)


class BooleanFormatStringDecoderTest(test_lib.BaseTestCase):
    """Boolean value format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.BooleanFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(b"\x01\x00\x00\x00")
        self.assertEqual(formatted_value, "true")

        formatted_value = test_decoder.FormatValue(b"\x00\x00\x00\x00")
        self.assertEqual(formatted_value, "false")


class DateTimeInSecondsFormatStringDecoderTest(test_lib.BaseTestCase):
    """Date and time value in seconds format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.DateTimeInSecondsFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(b"\x78\x9b\x69\x64")
        self.assertEqual(formatted_value, "2023-05-21 04:18:00")


class ErrorCodeFormatStringDecoderTest(test_lib.BaseTestCase):
    """Error code format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.ErrorCodeFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(b"\x16\x00\x00\x00")
        self.assertEqual(formatted_value, "Invalid argument")


class ExtendedErrorCodeFormatStringDecoderTest(test_lib.BaseTestCase):
    """Extended error code format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.ExtendedErrorCodeFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(b"\x02\x00\x00\x00")
        self.assertEqual(formatted_value, "[2: No such file or directory]")


class FileModeFormatStringDecoderTest(test_lib.BaseTestCase):
    """File mode format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.FileModeFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(b"\xc0\x01\x00\x00")
        self.assertEqual(formatted_value, "-rwx------")


class FloatingPointFormatStringDecoderTest(test_lib.BaseTestCase):
    """Floating-point format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.FloatingPointFormatStringDecoder()

        format_string_operator = unified_logging.FormatStringOperator(specifier="f")

        formatted_value = test_decoder.FormatValue(
            b"\xa4\x70\x45\x41", format_string_operator=format_string_operator
        )
        self.assertEqual(formatted_value, "12.340000")

        formatted_value = test_decoder.FormatValue(
            b"\xec\x51\xb8\x1e\x45\x1a\xb3\x40",
            format_string_operator=format_string_operator,
        )
        self.assertEqual(formatted_value, "4890.270000")


class IPv4FormatStringDecoderTest(test_lib.BaseTestCase):
    """IPv4 value format string decoder tests."""

    _VALUE_DATA = bytes(bytearray([0xC0, 0xA8, 0xCC, 0x62]))

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.IPv4FormatStringDecoder()

        formatted_value = test_decoder.FormatValue(self._VALUE_DATA)
        self.assertEqual(formatted_value, "192.168.204.98")


class IPv6FormatStringDecoderTest(test_lib.BaseTestCase):
    """IPv6 value format string decoder tests."""

    _VALUE_DATA = bytes(
        bytearray(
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
    )

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.IPv6FormatStringDecoder()

        formatted_value = test_decoder.FormatValue(self._VALUE_DATA)
        self.assertEqual(formatted_value, "2001:0db8:0000:0000:0000:ff00:0042:8329")


class LocationClientAuthorizationStatusFormatStringDecoder(test_lib.BaseTestCase):
    """Location client authorization status format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = (
            unified_logging.LocationClientAuthorizationStatusFormatStringDecoder()
        )

        formatted_value = test_decoder.FormatValue(b"\x02\x00\x00\x00")
        self.assertEqual(formatted_value, '"Denied"')


class LocationClientManagerStateFormatStringDecoderTest(test_lib.BaseTestCase):
    """Location client manager state value format string decoder tests."""

    _VALUE_DATA = bytes(bytearray([0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]))

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.LocationClientManagerStateFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(self._VALUE_DATA)
        self.assertEqual(
            formatted_value,
            ('{"locationRestricted":false,"locationServicesEnabledStatus":0}'),
        )


class LocationLocationManagerStateFormatStringDecoderTest(test_lib.BaseTestCase):
    """Location location manager state value format string decoder tests."""

    _VALUE_DATA_V1 = bytes(
        bytearray(
            [
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0xF0,
                0xBF,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x59,
                0x40,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0xF0,
                0x3F,
                0x01,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x01,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x01,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
            ]
        )
    )

    _VALUE_DATA_V2 = bytes(
        bytearray(
            [
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0xF0,
                0xBF,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x59,
                0x40,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0xF0,
                0x3F,
                0x01,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x01,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x01,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
            ]
        )
    )

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.LocationLocationManagerStateFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(self._VALUE_DATA_V1)
        # typos:disable
        expected_formatted_value = (
            '{"previousAuthorizationStatusValid":false,"paused":false,'
            '"requestingLocation":false,"desiredAccuracy":100,'
            '"allowsBackgroundLocationUpdates":false,'
            '"dynamicAccuracyReductionEnabled":false,"distanceFilter":-1,'
            '"allowsLocationPrompts":true,"activityType":72057594037927937,'
            '"pausesLocationUpdatesAutomatially":0,'
            '"showsBackgroundLocationIndicator":false,"updatingLocation":false,'
            '"requestingRanging":false,"updatingHeading":false,'
            '"previousAuthorizationStatus":0,"allowsMapCorrection":false,'
            '"allowsAlteredAccessoryLoctions":false,"updatingRanging":false,'
            '"limitsPrecision":false,"headingFilter":1}'
        )
        # typos:enable
        self.assertEqual(formatted_value, expected_formatted_value)

        test_decoder = unified_logging.LocationLocationManagerStateFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(self._VALUE_DATA_V2)
        # typos:disable
        expected_formatted_value = (
            '{"previousAuthorizationStatusValid":false,"paused":false,'
            '"requestingLocation":false,"updatingVehicleSpeed":false,'
            '"desiredAccuracy":100,"allowsBackgroundLocationUpdates":false,'
            '"dynamicAccuracyReductionEnabled":false,"distanceFilter":-1,'
            '"allowsLocationPrompts":true,"activityType":0,'
            '"groundAltitudeEnabled":false,"pausesLocationUpdatesAutomatially":1,'
            '"fusionInfoEnabled":false,"isAuthorizedForWidgetUpdates":false,'
            '"updatingVehicleHeading":false,"batchingLocation":false,'
            '"showsBackgroundLocationIndicator":false,"updatingLocation":false,'
            '"requestingRanging":false,"updatingHeading":false,'
            '"previousAuthorizationStatus":0,"allowsMapCorrection":true,'
            '"matchInfoEnabled":false,"allowsAlteredAccessoryLoctions":false,'
            '"updatingRanging":false,"limitsPrecision":false,'
            '"courtesyPromptNeeded":false,"headingFilter":1}'
        )
        # typos:enable
        self.assertEqual(formatted_value, expected_formatted_value)


class LocationEscapeOnlyFormatStringDecoderTest(test_lib.BaseTestCase):
    """Location escape only format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.LocationEscapeOnlyFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(b"")
        self.assertEqual(formatted_value, '""')

        formatted_value = test_decoder.FormatValue(
            b"NSBundle </System/Library/LocationBundles/TimeZone.bundle>"
        )
        self.assertEqual(
            formatted_value,
            ('"NSBundle <\\/System\\/Library\\/LocationBundles\\/TimeZone.bundle>"'),
        )


class LocationSQLiteResultFormatStringDecoderTest(test_lib.BaseTestCase):
    """Location SQLite result format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.LocationSQLiteResultFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(b"\x00\x00\x00\x00")
        self.assertEqual(formatted_value, '"SQLITE_OK"')


class MaskHashFormatStringDecoderTest(test_lib.BaseTestCase):
    """Mask hash format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.MaskHashFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(
            b"\x1d\x1f\xd3\xfb\xe9\xa6Fj\xb72\x7f\xb6\x98a\x02\xb2"
        )
        self.assertEqual(formatted_value, ("<mask.hash: 'HR/T++mmRmq3Mn+2mGECsg=='>"))

        formatted_value = test_decoder.FormatValue(b"")
        self.assertEqual(formatted_value, "<mask.hash: (null)>")


class MDNSDNSCountersFormatStringDecoderTest(test_lib.BaseTestCase):
    """mDNS DNS counters format string decoder tests."""

    _VALUE_DATA = bytes(bytearray([0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x01, 0x00]))

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.MDNSDNSCountersFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(self._VALUE_DATA)
        self.assertEqual(formatted_value, "1/0/0/0")


class MDNSDNSHeaderFormatStringDecoderTest(test_lib.BaseTestCase):
    """mDNS DNS header format string decoder tests."""

    _VALUE_DATA = bytes(
        bytearray(
            [0x00, 0x00, 0x81, 0x80, 0x00, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]
        )
    )

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.MDNSDNSHeaderFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(self._VALUE_DATA)
        self.assertEqual(
            formatted_value,
            (
                "id: 0x0000 (0), flags: 0x8180 (R/Query, RD, RA, NoError), "
                "counts: 1/0/0/0"
            ),
        )


class MDNSDNSIdentifierAndFlagsFormatStringDecoder(test_lib.BaseTestCase):
    """mDNS DNS header format string decoder tests."""

    _VALUE_DATA = bytes(bytearray([0x00, 0x01, 0xE9, 0x62, 0x00, 0x00, 0x00, 0x00]))

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.MDNSDNSIdentifierAndFlagsFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(self._VALUE_DATA)
        self.assertEqual(
            formatted_value,
            ("id: 0x62E9 (25321), flags: 0x0100 (Q/Query, RD, NoError)"),
        )


class MDNSProtocolFormatStringDecoderTest(test_lib.BaseTestCase):
    """mDNS protocol format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.MDNSProtocolFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(b"\x01\x00\x00\x00")
        self.assertEqual(formatted_value, "UDP")


class MDNSReasonFormatStringDecoder(test_lib.BaseTestCase):
    """mDNS reason format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.MDNSReasonFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(b"\x03\x00\x00\x00")
        self.assertEqual(formatted_value, "query-suppressed")


class MDNSResourceRecordTypeFormatStringDecoderTest(test_lib.BaseTestCase):
    """mDNS resource record type format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.MDNSResourceRecordTypeFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(b"\x01\x00\x00\x00")
        self.assertEqual(formatted_value, "A")


class OpenDirectoryErrorFormatStringDecoderTest(test_lib.BaseTestCase):
    """Open Directory error format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.OpenDirectoryErrorFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(b"\x00\x00\x00\x00")
        self.assertEqual(formatted_value, "ODNoError")


class OpenDirectoryMembershipDetailsFormatStringDecoderTest(test_lib.BaseTestCase):
    """Open Directory membership details format string decoder tests."""

    _VALUE_DATA1 = bytes(
        bytearray(
            [
                0x23,
                0x58,
                0x00,
                0x00,
                0x00,
                0x2F,
                0x4C,
                0x6F,
                0x63,
                0x61,
                0x6C,
                0x2F,
                0x44,
                0x65,
                0x66,
                0x61,
                0x75,
                0x6C,
                0x74,
                0x00,
            ]
        )
    )

    _VALUE_DATA2 = bytes(
        bytearray(
            [
                0x44,
                0x77,
                0x68,
                0x65,
                0x65,
                0x6C,
                0x00,
                0x2F,
                0x4C,
                0x6F,
                0x63,
                0x61,
                0x6C,
                0x2F,
                0x44,
                0x65,
                0x66,
                0x61,
                0x75,
                0x6C,
                0x74,
                0x00,
            ]
        )
    )

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = (
            unified_logging.OpenDirectoryMembershipDetailsFormatStringDecoder()
        )

        formatted_value = test_decoder.FormatValue(self._VALUE_DATA1)
        self.assertEqual(formatted_value, "user: 88@/Local/Default")

        formatted_value = test_decoder.FormatValue(self._VALUE_DATA2)
        self.assertEqual(formatted_value, "group: wheel@/Local/Default")


class OpenDirectoryMembershipTypeFormatStringDecoderTest(test_lib.BaseTestCase):
    """Open Directory membership type format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.OpenDirectoryMembershipTypeFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(b"\x06\x00\x00\x00")
        self.assertEqual(formatted_value, "UUID")


class SignedIntegerFormatStringDecoderTest(test_lib.BaseTestCase):
    """Signed integer format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.SignedIntegerFormatStringDecoder()

        format_string_operator = unified_logging.FormatStringOperator(specifier="d")

        formatted_value = test_decoder.FormatValue(
            b"\x01", format_string_operator=format_string_operator
        )
        self.assertEqual(formatted_value, "1")

        formatted_value = test_decoder.FormatValue(
            b"\x02\x01", format_string_operator=format_string_operator
        )
        self.assertEqual(formatted_value, "258")

        formatted_value = test_decoder.FormatValue(
            b"\x04\x03\x02\x01", format_string_operator=format_string_operator
        )
        self.assertEqual(formatted_value, "16909060")

        formatted_value = test_decoder.FormatValue(
            b"\x08\x07\x06\x05\x04\x03\x02\x01",
            format_string_operator=format_string_operator,
        )
        self.assertEqual(formatted_value, "72623859790382856")


class SignpostDescriptionAttributeFormatStringDecoderTest(test_lib.BaseTestCase):
    """Signpost description attribute value format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.SignpostDescriptionAttributeFormatStringDecoder()

        format_string_operator = unified_logging.FormatStringOperator(specifier="s")

        formatted_value = test_decoder.FormatValue(
            b"", format_string_operator=format_string_operator
        )
        self.assertEqual(
            formatted_value, ("__##__signpost.description#____#attribute#_##_###__##")
        )

        formatted_value = test_decoder.FormatValue(
            b"efilogin-helper", format_string_operator=format_string_operator
        )
        self.assertEqual(
            formatted_value,
            ("__##__signpost.description#____#attribute#_##_#efilogin-helper##__##"),
        )

        format_string_operator = unified_logging.FormatStringOperator(specifier="d")

        formatted_value = test_decoder.FormatValue(
            b"\x1d\xc6\x00\x00", format_string_operator=format_string_operator
        )
        self.assertEqual(
            formatted_value,
            ("__##__signpost.description#____#attribute#_##_#50717##__##"),
        )

        format_string_operator = unified_logging.FormatStringOperator(specifier="f")

        formatted_value = test_decoder.FormatValue(
            b"\xff\xff\xff\xff\x91\xff\xb9\x3f",
            format_string_operator=format_string_operator,
        )
        self.assertEqual(
            formatted_value,
            (
                "__##__signpost.description#____#attribute#_##_#"
                "0.1015559434890747##__##"
            ),
        )


class SignpostDescriptionTimeFormatStringDecoderTest(test_lib.BaseTestCase):
    """Signpost description time value format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.SignpostDescriptionTimeFormatStringDecoder(
            time="begin"
        )

        formatted_value = test_decoder.FormatValue(b"\x9f\x3b\xa6\x1e\xea\x00\x00\x00")
        self.assertEqual(
            formatted_value,
            ("__##__signpost.description#____#begin_time#_##_#1005536557983##__##"),
        )

        test_decoder = unified_logging.SignpostDescriptionTimeFormatStringDecoder(
            time="end"
        )

        formatted_value = test_decoder.FormatValue(b"\x4f\x2f\xc4\x2b\xea\x00\x00\x00")
        self.assertEqual(
            formatted_value,
            ("__##__signpost.description#____#end_time#_##_#1005756624719##__##"),
        )


class SignpostTelemetryNumberFormatStringDecoderTest(test_lib.BaseTestCase):
    """Signpost telemetry number value format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.SignpostTelemetryNumberFormatStringDecoder()

        format_string_operator = unified_logging.FormatStringOperator(specifier="d")

        formatted_value = test_decoder.FormatValue(
            b"\x09\x00\x00\x00", format_string_operator=format_string_operator
        )
        self.assertEqual(
            formatted_value, ("__##__signpost.telemetry#____#number1#_##_#9##__##")
        )

        format_string_operator = unified_logging.FormatStringOperator(specifier="f")

        formatted_value = test_decoder.FormatValue(
            b"\x00\x60\xbc\x40", format_string_operator=format_string_operator
        )
        self.assertEqual(
            formatted_value,
            ("__##__signpost.telemetry#____#number1#_##_#5.88671875##__##"),
        )

        formatted_value = test_decoder.FormatValue(
            b"\x00\x80\xbb\x40", format_string_operator=format_string_operator
        )
        self.assertEqual(
            formatted_value,
            ("__##__signpost.telemetry#____#number1#_##_#5.859375##__##"),
        )

        test_decoder = unified_logging.SignpostTelemetryNumberFormatStringDecoder(
            number=2
        )

        format_string_operator = unified_logging.FormatStringOperator(specifier="d")

        formatted_value = test_decoder.FormatValue(
            b"\x09\x00\x00\x00", format_string_operator=format_string_operator
        )
        self.assertEqual(
            formatted_value, ("__##__signpost.telemetry#____#number2#_##_#9##__##")
        )


class SignpostTelemetryStringFormatStringDecoderTest(test_lib.BaseTestCase):
    """Signpost telemetry string value format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.SignpostTelemetryStringFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(b"executeQueryBegin")
        self.assertEqual(
            formatted_value,
            ("__##__signpost.telemetry#____#string1#_##_#executeQueryBegin##__##"),
        )

        test_decoder = unified_logging.SignpostTelemetryStringFormatStringDecoder(
            number=2
        )

        formatted_value = test_decoder.FormatValue(b"executeQueryBegin")
        self.assertEqual(
            formatted_value,
            ("__##__signpost.telemetry#____#string2#_##_#executeQueryBegin##__##"),
        )


class SocketAddressFormatStringDecoderTest(test_lib.BaseTestCase):
    """Socket address value format string decoder tests."""

    _VALUE_DATA1 = bytes(
        bytearray(
            [
                0x10,
                0x02,
                0x00,
                0x00,
                0x17,
                0x32,
                0x62,
                0x82,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
            ]
        )
    )

    _VALUE_DATA2 = bytes(
        bytearray(
            [
                0x1C,
                0x1E,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
            ]
        )
    )

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.SocketAddressFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(b"")
        self.assertEqual(formatted_value, "<NULL>")

        formatted_value = test_decoder.FormatValue(self._VALUE_DATA1)
        self.assertEqual(formatted_value, "23.50.98.130")

        formatted_value = test_decoder.FormatValue(self._VALUE_DATA2)
        self.assertEqual(formatted_value, "::")


class StringFormatStringDecoderTest(test_lib.BaseTestCase):
    """String format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.StringFormatStringDecoder()

        format_string_operator = unified_logging.FormatStringOperator(specifier="s")

        formatted_value = test_decoder.FormatValue(
            b"", format_string_operator=format_string_operator
        )
        self.assertEqual(formatted_value, "(null)")

        formatted_value = test_decoder.FormatValue(
            b"test", format_string_operator=format_string_operator
        )
        self.assertEqual(formatted_value, "test")


class UnsignedIntegerFormatStringDecoderTest(test_lib.BaseTestCase):
    """Unsigned integer format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.UnsignedIntegerFormatStringDecoder()

        format_string_operator = unified_logging.FormatStringOperator(specifier="u")

        formatted_value = test_decoder.FormatValue(
            b"\x01", format_string_operator=format_string_operator
        )
        self.assertEqual(formatted_value, "1")

        formatted_value = test_decoder.FormatValue(
            b"\x02\x01", format_string_operator=format_string_operator
        )
        self.assertEqual(formatted_value, "258")

        formatted_value = test_decoder.FormatValue(
            b"\x04\x03\x02\x01", format_string_operator=format_string_operator
        )
        self.assertEqual(formatted_value, "16909060")

        formatted_value = test_decoder.FormatValue(
            b"\x08\x07\x06\x05\x04\x03\x02\x01",
            format_string_operator=format_string_operator,
        )
        self.assertEqual(formatted_value, "72623859790382856")

        format_string_operator = unified_logging.FormatStringOperator(
            flags="#", specifier="x"
        )

        formatted_value = test_decoder.FormatValue(
            b"\x00\x00\x00\x00", format_string_operator=format_string_operator
        )
        self.assertEqual(formatted_value, "0")

        formatted_value = test_decoder.FormatValue(
            b"\x01\x00\x00\x00", format_string_operator=format_string_operator
        )
        self.assertEqual(formatted_value, "0x1")


class UUIDFormatStringDecoderTest(test_lib.BaseTestCase):
    """UUID value format string decoder tests."""

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.UUIDFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(
            b"\x1d\x1f\xd3\xfb\xe9\xa6Fj\xb72\x7f\xb6\x98a\x02\xb2"
        )
        self.assertEqual(formatted_value, "1D1FD3FB-E9A6-466A-B732-7FB6986102B2")


class WindowsNTSecurityIdentifierFormatStringDecoderTest(test_lib.BaseTestCase):
    """Open Directory membership details format string decoder tests."""

    _VALUE_DATA = bytes(
        bytearray(
            [
                0x01,
                0x05,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x05,
                0x15,
                0x00,
                0x00,
                0x00,
                0x16,
                0x00,
                0x00,
                0x00,
                0x17,
                0x00,
                0x00,
                0x00,
                0x18,
                0x00,
                0x00,
                0x00,
                0x19,
                0x00,
                0x00,
                0x00,
            ]
        )
    )

    def testFormatValue(self):
        """Tests the FormatValue function."""
        test_decoder = unified_logging.WindowsNTSecurityIdentifierFormatStringDecoder()

        formatted_value = test_decoder.FormatValue(self._VALUE_DATA)
        self.assertEqual(formatted_value, "S-1-5-21-22-23-24-25")


class DSCFileTest(test_lib.BaseTestCase):
    """Shared-Cache Strings (dsc) file tests."""

    # pylint: disable=protected-access

    def testReadFileHeader(self):
        """Tests the _ReadFileHeader function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.DSCFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(
            ["unified_logging", "uuidtext", "dsc", "dsc-version2"]
        )
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            file_header = test_file._ReadFileHeader(file_object)

        self.assertEqual(file_header.signature, b"hcsd")
        self.assertEqual(file_header.major_format_version, 2)
        self.assertEqual(file_header.minor_format_version, 0)
        self.assertEqual(file_header.number_of_ranges, 263)
        self.assertEqual(file_header.number_of_uuids, 200)

    def testReadImagePath(self):
        """Tests the _ReadImagePath function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.DSCFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(
            ["unified_logging", "uuidtext", "dsc", "dsc-version1"]
        )
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            uuid_path = test_file._ReadImagePath(file_object, 3202606)

        expected_uuid_path = (
            "/System/Library/Extensions/AppleBCMWLANFirmware_Hashstore.kext/"
            "AppleBCMWLANFirmware_Hashstore"
        )
        self.assertEqual(uuid_path, expected_uuid_path)

    def testReadRangeDescriptors(self):
        """Test the _ReadRangeDescriptors function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.DSCFile(output_writer=output_writer)

        # Testing Version 1
        test_file_path = self._GetTestFilePath(
            ["unified_logging", "uuidtext", "dsc", "dsc-version1"]
        )
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            ranges = list(test_file._ReadRangeDescriptors(file_object, 16, 1, 252))

        self.assertEqual(len(ranges), 252)
        self.assertEqual(ranges[64].range_offset, 1756712)
        self.assertEqual(ranges[64].range_size, 3834)

        # Testing version 2
        test_file_path = self._GetTestFilePath(
            ["unified_logging", "uuidtext", "dsc", "dsc-version2"]
        )
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            ranges = list(test_file._ReadRangeDescriptors(file_object, 16, 2, 263))

        self.assertEqual(len(ranges), 263)
        self.assertEqual(ranges[10].data_offset, 64272)
        self.assertEqual(ranges[10].range_offset, 194710)
        self.assertEqual(ranges[10].range_size, 39755)

    # TODO: add test for _ReadString

    def testReadUUIDDescriptors(self):
        """Test the _ReadUUIDDescriptors function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.DSCFile(output_writer=output_writer)

        # Testing Version 1
        test_file_path = self._GetTestFilePath(
            ["unified_logging", "uuidtext", "dsc", "dsc-version1"]
        )
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            uuids = list(test_file._ReadUUIDDescriptors(file_object, 4048, 1, 196))

        self.assertEqual(len(uuids), 196)
        self.assertEqual(uuids[42].text_offset, 9191424)
        self.assertEqual(uuids[42].text_size, 223732)
        expected_path = "/System/Library/Extensions/AppleH8ADBE0.kext/AppleH8ADBE0"
        self.assertEqual(uuids[42].image_path, expected_path)

        # Testing Version 2
        test_file_path = self._GetTestFilePath(
            ["unified_logging", "uuidtext", "dsc", "dsc-version2"]
        )
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            uuids = list(test_file._ReadUUIDDescriptors(file_object, 6328, 2, 200))

        self.assertEqual(len(uuids), 200)
        self.assertEqual(uuids[197].text_offset, 26816512)
        self.assertEqual(uuids[197].text_size, 43736)
        expected_path = "/System/Library/Extensions/AppleD2207PMU.kext/AppleD2207PMU"
        self.assertEqual(uuids[197].image_path, expected_path)

    # TODO: add test for GetImageValues

    def testReadFileObject(self):
        """Tests the ReadFileObject function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.DSCFile(output_writer=output_writer)

        # TODO: test of 8E21CAB1DCF936B49F85CF860E6F34EC currently failing.
        test_file_path = self._GetTestFilePath(
            ["unified_logging", "uuidtext", "dsc", "dsc-version1"]
        )
        # 'unified_logging', 'uuidtext', 'dsc',
        # '8E21CAB1DCF936B49F85CF860E6F34EC'])
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)
        test_file.Close()


class TimesyncDatabaseFileTest(test_lib.BaseTestCase):
    """Tests for the timesync database file."""

    # pylint: disable=protected-access

    def testReadFileRecord(self):
        """Tests the _ReadRecord method."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TimesyncDatabaseFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(
            ["unified_logging", "timesync", "0000000000000002.timesync"]
        )
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            # Boot record
            record, _ = test_file._ReadRecord(file_object, 0)

            self.assertEqual(record.signature, b"\xb0\xbb")
            self.assertEqual(record.record_size, 48)
            self.assertEqual(record.timebase_numerator, 125)
            self.assertEqual(record.timebase_denominator, 3)
            self.assertEqual(record.timestamp, 1541730321839294000)
            self.assertEqual(record.time_zone_offset, 480)
            self.assertEqual(record.daylight_saving_flag, 0)

            # sync record
            record, _ = test_file._ReadRecord(file_object, 48)

            self.assertEqual(record.signature, b"Ts")
            self.assertEqual(record.record_size, 32)
            self.assertEqual(record.kernel_time, 494027973)
            self.assertEqual(record.timestamp, 1541730337313716000)
            self.assertEqual(record.time_zone_offset, 480)
            self.assertEqual(record.daylight_saving_flag, 0)

    def testReadFileObject(self):
        """Tests the ReadFileObject method."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TimesyncDatabaseFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(
            ["unified_logging", "timesync", "0000000000000002.timesync"]
        )
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)
        test_file.Close()


class TraceV3FileTest(test_lib.BaseTestCase):
    """Apple Unified Logging and Activity Tracing (tracev3) file tests."""

    # pylint: disable=protected-access

    _FIREHOSE_CHUNK_DATA = bytes(
        bytearray(
            [
                0x92,
                0x16,
                0x07,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0xD0,
                0x3B,
                0x15,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x18,
                0x01,
                0x00,
                0x10,
                0x00,
                0x00,
                0x01,
                0x02,
                0x30,
                0xB3,
                0x7D,
                0x7A,
                0x48,
                0x5B,
                0x00,
                0x00,
                0x04,
                0x00,
                0x05,
                0x06,
                0xCD,
                0x83,
                0x7C,
                0x08,
                0x0F,
                0xE8,
                0xAE,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x10,
                0x00,
                0xA0,
                0x00,
                0x20,
                0x3B,
                0xEA,
                0x00,
                0x00,
                0x00,
                0x00,
                0x80,
                0x64,
                0xCA,
                0x6C,
                0x08,
                0x61,
                0x00,
                0x15,
                0x22,
                0x02,
                0x42,
                0x04,
                0x00,
                0x00,
                0x2C,
                0x00,
                0x22,
                0x04,
                0x2C,
                0x00,
                0x57,
                0x00,
                0x73,
                0x79,
                0x73,
                0x74,
                0x65,
                0x6D,
                0x67,
                0x72,
                0x6F,
                0x75,
                0x70,
                0x2E,
                0x63,
                0x6F,
                0x6D,
                0x2E,
                0x61,
                0x70,
                0x70,
                0x6C,
                0x65,
                0x2E,
                0x63,
                0x6F,
                0x6E,
                0x66,
                0x69,
                0x67,
                0x75,
                0x72,
                0x61,
                0x74,
                0x69,
                0x6F,
                0x6E,
                0x70,
                0x72,
                0x6F,
                0x66,
                0x69,
                0x6C,
                0x65,
                0x73,
                0x00,
                0x2F,
                0x70,
                0x72,
                0x69,
                0x76,
                0x61,
                0x74,
                0x65,
                0x2F,
                0x76,
                0x61,
                0x72,
                0x2F,
                0x63,
                0x6F,
                0x6E,
                0x74,
                0x61,
                0x69,
                0x6E,
                0x65,
                0x72,
                0x73,
                0x2F,
                0x53,
                0x68,
                0x61,
                0x72,
                0x65,
                0x64,
                0x2F,
                0x53,
                0x79,
                0x73,
                0x74,
                0x65,
                0x6D,
                0x47,
                0x72,
                0x6F,
                0x75,
                0x70,
                0x2F,
                0x73,
                0x79,
                0x73,
                0x74,
                0x65,
                0x6D,
                0x67,
                0x72,
                0x6F,
                0x75,
                0x70,
                0x2E,
                0x63,
                0x6F,
                0x6D,
                0x2E,
                0x61,
                0x70,
                0x70,
                0x6C,
                0x65,
                0x2E,
                0x63,
                0x6F,
                0x6E,
                0x66,
                0x69,
                0x67,
                0x75,
                0x72,
                0x61,
                0x74,
                0x69,
                0x6F,
                0x6E,
                0x70,
                0x72,
                0x6F,
                0x66,
                0x69,
                0x6C,
                0x65,
                0x73,
                0x00,
                0x04,
                0x00,
                0x04,
                0x06,
                0xB8,
                0x4B,
                0xA8,
                0x01,
                0x79,
                0xE8,
                0xAE,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x6D,
                0x72,
                0xC4,
                0x2C,
                0x10,
                0x00,
                0x09,
                0x00,
                0x94,
                0x5A,
                0xA2,
                0x01,
                0x7F,
                0x00,
                0x03,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x04,
                0x00,
                0x04,
                0x06,
                0xB8,
                0x4B,
                0xA8,
                0x01,
                0x79,
                0xE8,
                0xAE,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0xCB,
                0xBC,
                0xC4,
                0x2C,
                0x10,
                0x00,
                0x09,
                0x00,
                0x94,
                0x5A,
                0xA2,
                0x01,
                0x7F,
                0x00,
                0x03,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
            ]
        )
    )

    _FIREHOSE_TRACEPOINT_ACTIVITY_DATA = bytes(
        bytearray(
            [
                0xE0,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x80,
                0x3B,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0xE0,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x80,
                0xE1,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x80,
                0x48,
                0x7E,
                0x04,
                0x00,
            ]
        )
    )

    _FIREHOSE_TRACEPOINT_BACKTRACE_DATA = bytes(
        bytearray(
            [
                0x01,
                0x00,
                0x12,
                0x04,
                0x0F,
                0x00,
                0x4C,
                0xBC,
                0x4B,
                0x90,
                0x32,
                0x9D,
                0x37,
                0xF0,
                0xB9,
                0x4A,
                0x0D,
                0x62,
                0x25,
                0x42,
                0x73,
                0xD0,
                0xC3,
                0x91,
                0x23,
                0xBF,
                0x9D,
                0x62,
                0x35,
                0x77,
                0xA1,
                0x1F,
                0x0A,
                0x97,
                0xCC,
                0x4D,
                0x99,
                0x91,
                0x51,
                0x15,
                0xC8,
                0xEF,
                0xBC,
                0x57,
                0x32,
                0xDB,
                0x91,
                0xC6,
                0x71,
                0xB6,
                0x1A,
                0x79,
                0x96,
                0x6E,
                0x4B,
                0xE7,
                0x11,
                0x04,
                0x3C,
                0x12,
                0x38,
                0xBD,
                0xB2,
                0xF8,
                0x2C,
                0x1E,
                0xD6,
                0xA3,
                0xFD,
                0x8D,
                0x7E,
                0x99,
                0x0E,
                0x00,
                0x89,
                0x0F,
                0x08,
                0x00,
                0x25,
                0x13,
                0x07,
                0x00,
                0x9F,
                0x14,
                0x07,
                0x00,
                0xCC,
                0x20,
                0x00,
                0x00,
                0x17,
                0x33,
                0x00,
                0x00,
                0x78,
                0xFC,
                0x00,
                0x00,
                0xBB,
                0xF8,
                0x00,
                0x00,
                0x17,
                0xDF,
                0x0B,
                0x00,
                0xFF,
                0xEF,
                0x07,
                0x00,
                0x6C,
                0xDE,
                0x07,
                0x00,
                0x0A,
                0xFD,
                0x05,
                0x00,
                0x87,
                0xA7,
                0x0E,
                0x00,
                0x1B,
                0xF8,
                0x0A,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x03,
                0x03,
                0x03,
                0x03,
                0x02,
                0x02,
                0x02,
                0x02,
                0x01,
                0x01,
                0x01,
                0x00,
                0x00,
                0x03,
                0xFF,
            ]
        )
    )

    _FIREHOSE_TRACEPOINT_LOG_DATA = bytes(
        bytearray(
            [
                0x6C,
                0x86,
                0x03,
                0x00,
                0x06,
                0x00,
                0x08,
                0x23,
                0x01,
                0x41,
                0x04,
                0x00,
                0x00,
                0x00,
                0x00,
            ]
        )
    )

    _FIREHOSE_TRACEPOINT_LOSS_DATA = bytes(
        bytearray(
            [
                0xCE,
                0x9A,
                0x31,
                0x07,
                0x00,
                0x00,
                0x00,
                0x00,
                0x95,
                0xAA,
                0xEF,
                0x56,
                0x00,
                0x00,
                0x00,
                0x00,
                0x3F,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
            ]
        )
    )

    _FIREHOSE_TRACEPOINT_TRACE_DATA1 = bytes(bytearray([0x2B, 0xF4, 0x03, 0x00, 0x00]))

    _FIREHOSE_TRACEPOINT_TRACE_DATA2 = bytes(
        bytearray(
            [
                0xF6,
                0x21,
                0x01,
                0x00,
                0xB0,
                0x60,
                0xE1,
                0x4B,
                0xFB,
                0x7F,
                0x00,
                0x00,
                0xC8,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x08,
                0x08,
                0x02,
            ]
        )
    )

    _HEADER_CHUNK_DATA = bytes(
        bytearray(
            [
                0x7D,
                0x00,
                0x00,
                0x00,
                0x03,
                0x00,
                0x00,
                0x00,
                0xC2,
                0x55,
                0xE0,
                0xB5,
                0x32,
                0x3F,
                0x00,
                0x00,
                0xB6,
                0xCC,
                0x56,
                0x62,
                0x00,
                0x00,
                0x00,
                0x00,
                0x9A,
                0x34,
                0x05,
                0x00,
                0x2C,
                0x01,
                0x00,
                0x00,
                0x01,
                0x00,
                0x00,
                0x00,
                0x01,
                0x00,
                0x00,
                0x00,
                0x00,
                0x61,
                0x00,
                0x00,
                0x08,
                0x00,
                0x00,
                0x00,
                0xC9,
                0x23,
                0xA5,
                0x1E,
                0x8C,
                0x5B,
                0x00,
                0x00,
                0x01,
                0x61,
                0x00,
                0x00,
                0x38,
                0x00,
                0x00,
                0x00,
                0x0C,
                0x00,
                0x00,
                0x01,
                0x01,
                0x00,
                0x00,
                0x00,
                0x31,
                0x39,
                0x44,
                0x35,
                0x32,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x4A,
                0x39,
                0x36,
                0x41,
                0x50,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x02,
                0x61,
                0x00,
                0x00,
                0x18,
                0x00,
                0x00,
                0x00,
                0xA6,
                0xEB,
                0xC8,
                0xE3,
                0x0A,
                0x1C,
                0x40,
                0xE8,
                0x93,
                0xB9,
                0xDA,
                0x3A,
                0x7F,
                0x67,
                0x1D,
                0x19,
                0x1E,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x03,
                0x61,
                0x00,
                0x00,
                0x30,
                0x00,
                0x00,
                0x00,
                0x2F,
                0x76,
                0x61,
                0x72,
                0x2F,
                0x64,
                0x62,
                0x2F,
                0x74,
                0x69,
                0x6D,
                0x65,
                0x7A,
                0x6F,
                0x6E,
                0x65,
                0x2F,
                0x7A,
                0x6F,
                0x6E,
                0x65,
                0x69,
                0x6E,
                0x66,
                0x6F,
                0x2F,
                0x41,
                0x6D,
                0x65,
                0x72,
                0x69,
                0x63,
                0x61,
                0x2F,
                0x54,
                0x6F,
                0x72,
                0x6F,
                0x6E,
                0x74,
                0x6F,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
            ]
        )
    )

    _OVERSIZE_CHUNK_DATA = bytes(
        bytearray(
            [
                0x5B,
                0xD9,
                0x06,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x4E,
                0x84,
                0x14,
                0x00,
                0x02,
                0x00,
                0x00,
                0x00,
                0xF7,
                0x1B,
                0xE0,
                0x3B,
                0x8C,
                0x5B,
                0x00,
                0x00,
                0x2C,
                0x00,
                0x00,
                0x00,
                0x19,
                0x04,
                0x00,
                0x00,
                0x22,
                0x02,
                0x22,
                0x04,
                0x00,
                0x00,
                0x29,
                0x00,
                0x42,
                0x04,
                0x29,
                0x00,
                0xE2,
                0x03,
                0x2D,
                0x5B,
                0x44,
                0x6F,
                0x77,
                0x6E,
                0x6C,
                0x6F,
                0x61,
                0x64,
                0x4D,
                0x61,
                0x6E,
                0x61,
                0x67,
                0x65,
                0x72,
                0x20,
                0x73,
                0x65,
                0x6E,
                0x64,
                0x45,
                0x76,
                0x65,
                0x6E,
                0x74,
                0x73,
                0x3A,
                0x73,
                0x65,
                0x73,
                0x73,
                0x69,
                0x6F,
                0x6E,
                0x49,
                0x64,
                0x3A,
                0x5D,
                0x00,
                0x53,
                0x65,
                0x6E,
                0x64,
                0x69,
                0x6E,
                0x67,
                0x20,
                0x73,
                0x70,
                0x6C,
                0x75,
                0x6E,
                0x6B,
                0x20,
                0x65,
                0x76,
                0x65,
                0x6E,
                0x74,
                0x3A,
                0x7B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x63,
                0x6C,
                0x69,
                0x65,
                0x6E,
                0x74,
                0x49,
                0x64,
                0x20,
                0x3D,
                0x20,
                0x22,
                0x31,
                0x45,
                0x33,
                0x38,
                0x31,
                0x42,
                0x37,
                0x32,
                0x2D,
                0x37,
                0x36,
                0x30,
                0x33,
                0x2D,
                0x34,
                0x38,
                0x30,
                0x31,
                0x2D,
                0x39,
                0x30,
                0x35,
                0x37,
                0x2D,
                0x36,
                0x34,
                0x31,
                0x37,
                0x39,
                0x39,
                0x32,
                0x43,
                0x39,
                0x35,
                0x35,
                0x37,
                0x22,
                0x3B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x65,
                0x76,
                0x65,
                0x6E,
                0x74,
                0x73,
                0x20,
                0x3D,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x28,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x7B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x42,
                0x75,
                0x69,
                0x6C,
                0x64,
                0x56,
                0x65,
                0x72,
                0x73,
                0x69,
                0x6F,
                0x6E,
                0x20,
                0x3D,
                0x20,
                0x31,
                0x39,
                0x44,
                0x35,
                0x32,
                0x3B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x48,
                0x57,
                0x4D,
                0x6F,
                0x64,
                0x65,
                0x6C,
                0x53,
                0x74,
                0x72,
                0x20,
                0x3D,
                0x20,
                0x4A,
                0x39,
                0x36,
                0x41,
                0x50,
                0x3B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x4D,
                0x6F,
                0x62,
                0x69,
                0x6C,
                0x65,
                0x41,
                0x73,
                0x73,
                0x65,
                0x74,
                0x41,
                0x73,
                0x73,
                0x65,
                0x74,
                0x41,
                0x75,
                0x64,
                0x69,
                0x65,
                0x6E,
                0x63,
                0x65,
                0x20,
                0x3D,
                0x20,
                0x22,
                0x30,
                0x31,
                0x63,
                0x31,
                0x64,
                0x36,
                0x38,
                0x32,
                0x2D,
                0x36,
                0x65,
                0x38,
                0x66,
                0x2D,
                0x34,
                0x39,
                0x30,
                0x38,
                0x2D,
                0x62,
                0x37,
                0x32,
                0x34,
                0x2D,
                0x35,
                0x35,
                0x30,
                0x31,
                0x66,
                0x65,
                0x33,
                0x66,
                0x35,
                0x65,
                0x35,
                0x63,
                0x22,
                0x3B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x52,
                0x65,
                0x6C,
                0x65,
                0x61,
                0x73,
                0x65,
                0x54,
                0x79,
                0x70,
                0x65,
                0x20,
                0x3D,
                0x20,
                0x55,
                0x6E,
                0x6B,
                0x6E,
                0x6F,
                0x77,
                0x6E,
                0x3B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x61,
                0x73,
                0x73,
                0x65,
                0x74,
                0x52,
                0x65,
                0x63,
                0x65,
                0x69,
                0x70,
                0x74,
                0x44,
                0x61,
                0x74,
                0x61,
                0x20,
                0x3D,
                0x20,
                0x22,
                0x54,
                0x6F,
                0x74,
                0x61,
                0x6C,
                0x3A,
                0x20,
                0x32,
                0x20,
                0x28,
                0x4D,
                0x69,
                0x73,
                0x73,
                0x69,
                0x6E,
                0x67,
                0x3A,
                0x20,
                0x30,
                0x20,
                0x56,
                0x61,
                0x6C,
                0x69,
                0x64,
                0x3A,
                0x20,
                0x32,
                0x20,
                0x45,
                0x78,
                0x70,
                0x69,
                0x72,
                0x65,
                0x64,
                0x3A,
                0x20,
                0x30,
                0x20,
                0x45,
                0x72,
                0x72,
                0x6F,
                0x72,
                0x73,
                0x3A,
                0x20,
                0x30,
                0x29,
                0x20,
                0x45,
                0x72,
                0x72,
                0x6F,
                0x72,
                0x43,
                0x6F,
                0x64,
                0x65,
                0x73,
                0x3A,
                0x20,
                0x28,
                0x5C,
                0x6E,
                0x29,
                0x22,
                0x3B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x61,
                0x73,
                0x73,
                0x65,
                0x74,
                0x54,
                0x79,
                0x70,
                0x65,
                0x20,
                0x3D,
                0x20,
                0x22,
                0x63,
                0x6F,
                0x6D,
                0x2E,
                0x61,
                0x70,
                0x70,
                0x6C,
                0x65,
                0x2E,
                0x4D,
                0x6F,
                0x62,
                0x69,
                0x6C,
                0x65,
                0x41,
                0x73,
                0x73,
                0x65,
                0x74,
                0x2E,
                0x53,
                0x6F,
                0x66,
                0x74,
                0x77,
                0x61,
                0x72,
                0x65,
                0x55,
                0x70,
                0x64,
                0x61,
                0x74,
                0x65,
                0x22,
                0x3B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x62,
                0x61,
                0x73,
                0x65,
                0x55,
                0x72,
                0x6C,
                0x20,
                0x3D,
                0x20,
                0x22,
                0x68,
                0x74,
                0x74,
                0x70,
                0x73,
                0x3A,
                0x2F,
                0x2F,
                0x6D,
                0x65,
                0x73,
                0x75,
                0x2E,
                0x61,
                0x70,
                0x70,
                0x6C,
                0x65,
                0x2E,
                0x63,
                0x6F,
                0x6D,
                0x2F,
                0x61,
                0x73,
                0x73,
                0x65,
                0x74,
                0x73,
                0x2F,
                0x22,
                0x3B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x63,
                0x75,
                0x72,
                0x72,
                0x65,
                0x6E,
                0x74,
                0x4F,
                0x53,
                0x56,
                0x65,
                0x72,
                0x73,
                0x69,
                0x6F,
                0x6E,
                0x20,
                0x3D,
                0x20,
                0x22,
                0x31,
                0x35,
                0x2E,
                0x33,
                0x2E,
                0x31,
                0x22,
                0x3B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x65,
                0x76,
                0x65,
                0x6E,
                0x74,
                0x20,
                0x3D,
                0x20,
                0x63,
                0x61,
                0x74,
                0x61,
                0x6C,
                0x6F,
                0x67,
                0x4C,
                0x6F,
                0x6F,
                0x6B,
                0x75,
                0x70,
                0x3B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x65,
                0x76,
                0x65,
                0x6E,
                0x74,
                0x54,
                0x69,
                0x6D,
                0x65,
                0x20,
                0x3D,
                0x20,
                0x31,
                0x36,
                0x34,
                0x39,
                0x38,
                0x35,
                0x35,
                0x36,
                0x39,
                0x30,
                0x37,
                0x36,
                0x34,
                0x3B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x65,
                0x76,
                0x65,
                0x6E,
                0x74,
                0x55,
                0x75,
                0x69,
                0x64,
                0x20,
                0x3D,
                0x20,
                0x22,
                0x32,
                0x44,
                0x43,
                0x45,
                0x33,
                0x32,
                0x45,
                0x35,
                0x2D,
                0x30,
                0x43,
                0x45,
                0x44,
                0x2D,
                0x34,
                0x45,
                0x33,
                0x42,
                0x2D,
                0x42,
                0x30,
                0x45,
                0x33,
                0x2D,
                0x44,
                0x31,
                0x43,
                0x44,
                0x37,
                0x38,
                0x36,
                0x33,
                0x33,
                0x46,
                0x32,
                0x35,
                0x22,
                0x3B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x68,
                0x74,
                0x74,
                0x70,
                0x43,
                0x6F,
                0x64,
                0x65,
                0x20,
                0x3D,
                0x20,
                0x32,
                0x30,
                0x30,
                0x3B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x70,
                0x61,
                0x6C,
                0x6C,
                0x61,
                0x73,
                0x43,
                0x6C,
                0x69,
                0x65,
                0x6E,
                0x74,
                0x4E,
                0x6F,
                0x6E,
                0x63,
                0x65,
                0x20,
                0x3D,
                0x20,
                0x22,
                0x42,
                0x34,
                0x37,
                0x35,
                0x38,
                0x31,
                0x44,
                0x31,
                0x2D,
                0x33,
                0x37,
                0x44,
                0x35,
                0x2D,
                0x34,
                0x46,
                0x43,
                0x37,
                0x2D,
                0x42,
                0x41,
                0x32,
                0x34,
                0x2D,
                0x44,
                0x44,
                0x37,
                0x44,
                0x42,
                0x43,
                0x35,
                0x42,
                0x30,
                0x43,
                0x39,
                0x35,
                0x22,
                0x3B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x72,
                0x65,
                0x70,
                0x6F,
                0x72,
                0x74,
                0x56,
                0x65,
                0x72,
                0x73,
                0x69,
                0x6F,
                0x6E,
                0x20,
                0x3D,
                0x20,
                0x32,
                0x3B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x73,
                0x65,
                0x73,
                0x73,
                0x69,
                0x6F,
                0x6E,
                0x49,
                0x64,
                0x20,
                0x3D,
                0x20,
                0x22,
                0x31,
                0x45,
                0x33,
                0x38,
                0x31,
                0x42,
                0x37,
                0x32,
                0x2D,
                0x37,
                0x36,
                0x30,
                0x33,
                0x2D,
                0x34,
                0x38,
                0x30,
                0x31,
                0x2D,
                0x39,
                0x30,
                0x35,
                0x37,
                0x2D,
                0x36,
                0x34,
                0x31,
                0x37,
                0x39,
                0x39,
                0x32,
                0x43,
                0x39,
                0x35,
                0x35,
                0x37,
                0x22,
                0x3B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x73,
                0x70,
                0x6C,
                0x75,
                0x6E,
                0x6B,
                0x52,
                0x65,
                0x73,
                0x75,
                0x6C,
                0x74,
                0x4B,
                0x65,
                0x79,
                0x20,
                0x3D,
                0x20,
                0x73,
                0x75,
                0x63,
                0x63,
                0x65,
                0x73,
                0x73,
                0x3B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x74,
                0x79,
                0x70,
                0x65,
                0x20,
                0x3D,
                0x20,
                0x62,
                0x61,
                0x63,
                0x6B,
                0x67,
                0x72,
                0x6F,
                0x75,
                0x6E,
                0x64,
                0x44,
                0x69,
                0x73,
                0x63,
                0x72,
                0x65,
                0x74,
                0x69,
                0x6F,
                0x6E,
                0x61,
                0x72,
                0x79,
                0x3B,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x20,
                0x7D,
                0x0A,
                0x20,
                0x20,
                0x20,
                0x20,
                0x29,
                0x3B,
                0x0A,
                0x7D,
                0x00,
            ]
        )
    )

    _SIMPLEDUMP_CHUNK_DATA = bytes(
        bytearray(
            [
                0x01,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x07,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x4F,
                0x95,
                0xD2,
                0x21,
                0x00,
                0x00,
                0x00,
                0x00,
                0x5F,
                0x07,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x44,
                0x85,
                0x03,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x1D,
                0x62,
                0x53,
                0x53,
                0xA9,
                0xFA,
                0x3E,
                0xC9,
                0x94,
                0xC0,
                0xB2,
                0x95,
                0x23,
                0x15,
                0xB2,
                0xD2,
                0xBE,
                0x7F,
                0xE6,
                0xAD,
                0x45,
                0x60,
                0x3A,
                0xE2,
                0x88,
                0x3E,
                0x43,
                0x2F,
                0x78,
                0xB4,
                0x50,
                0x62,
                0x01,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x2A,
                0x00,
                0x00,
                0x00,
                0x53,
                0x6B,
                0x69,
                0x70,
                0x70,
                0x69,
                0x6E,
                0x67,
                0x20,
                0x62,
                0x6F,
                0x6F,
                0x74,
                0x2D,
                0x74,
                0x61,
                0x73,
                0x6B,
                0x3A,
                0x20,
                0x72,
                0x65,
                0x73,
                0x74,
                0x6F,
                0x72,
                0x65,
                0x2D,
                0x64,
                0x61,
                0x74,
                0x61,
                0x70,
                0x61,
                0x72,
                0x74,
                0x69,
                0x74,
                0x69,
                0x6F,
                0x6E,
                0x00,
            ]
        )
    )

    _STATEDUMP_CHUNK_DATA = bytes(
        bytearray(
            [
                0x91,
                0x75,
                0x04,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0xCA,
                0x5B,
                0x0D,
                0x00,
                0x0E,
                0x00,
                0x00,
                0x00,
                0x83,
                0xA3,
                0x1D,
                0x3A,
                0x8D,
                0x5B,
                0x00,
                0x00,
                0x29,
                0xD2,
                0xEA,
                0x00,
                0x00,
                0x00,
                0x00,
                0x80,
                0x08,
                0x1B,
                0x5E,
                0x9E,
                0x59,
                0xEA,
                0x39,
                0xCD,
                0x83,
                0xC9,
                0xEE,
                0xDB,
                0x68,
                0xA8,
                0x40,
                0x76,
                0x01,
                0x00,
                0x00,
                0x00,
                0x2A,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x53,
                0x70,
                0x72,
                0x69,
                0x6E,
                0x67,
                0x42,
                0x6F,
                0x61,
                0x72,
                0x64,
                0x20,
                0x2D,
                0x20,
                0x43,
                0x6F,
                0x6D,
                0x62,
                0x69,
                0x6E,
                0x65,
                0x64,
                0x20,
                0x4C,
                0x69,
                0x73,
                0x74,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x62,
                0x70,
                0x6C,
                0x69,
                0x73,
                0x74,
                0x30,
                0x30,
                0x50,
                0x08,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x01,
                0x01,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x01,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x00,
                0x09,
            ]
        )
    )

    def testCalculateFormatStringReference(self):
        """Tests the _CalculateFormatStringReference function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TraceV3File(output_writer=output_writer)

        tracepoint_data_object_tuple = collections.namedtuple(
            "tracepoint_data_object", ["large_offset_data", "large_shared_cache_data"]
        )

        tracepoint_data_object = tracepoint_data_object_tuple(
            large_offset_data=0, large_shared_cache_data=0
        )

        string_reference, is_dynamic = test_file._CalculateFormatStringReference(
            tracepoint_data_object, 0x00964B95
        )
        self.assertEqual(string_reference, 0x964B95)
        self.assertFalse(is_dynamic)

        string_reference, is_dynamic = test_file._CalculateFormatStringReference(
            tracepoint_data_object, 0x8000D8E2
        )
        self.assertEqual(string_reference, 0xD8E2)
        self.assertTrue(is_dynamic)

        tracepoint_data_object = tracepoint_data_object_tuple(
            large_offset_data=0xFF4B, large_shared_cache_data=0
        )

        string_reference, is_dynamic = test_file._CalculateFormatStringReference(
            tracepoint_data_object, 0x28DD2B31
        )
        self.assertEqual(string_reference, 0x7FA5A8DD2B31)
        self.assertFalse(is_dynamic)

        tracepoint_data_object = tracepoint_data_object_tuple(
            large_offset_data=0x0001, large_shared_cache_data=0x0002
        )

        string_reference, is_dynamic = test_file._CalculateFormatStringReference(
            tracepoint_data_object, 0x15A557C5
        )
        self.assertEqual(string_reference, 0x115A557C5)
        self.assertFalse(is_dynamic)

        tracepoint_data_object = tracepoint_data_object_tuple(
            large_offset_data=0x0001, large_shared_cache_data=0x0011
        )

        string_reference, is_dynamic = test_file._CalculateFormatStringReference(
            tracepoint_data_object, 0x6C8FBBD0
        )
        self.assertEqual(string_reference, 0x8EC8FBBD0)
        self.assertFalse(is_dynamic)

        tracepoint_data_object = tracepoint_data_object_tuple(
            large_offset_data=0x8008, large_shared_cache_data=0x0002
        )

        string_reference, is_dynamic = test_file._CalculateFormatStringReference(
            tracepoint_data_object, 0x117A0720
        )
        self.assertEqual(string_reference, 0x1117A0720)
        self.assertFalse(is_dynamic)

    def testCalculateNameStringReference(self):
        """Tests the _CalculateNameStringReference function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TraceV3File(output_writer=output_writer)

        tracepoint_data_object_tuple = collections.namedtuple(
            "tracepoint_data_object",
            ["name_string_reference_lower", "name_string_reference_upper"],
        )

        tracepoint_data_object = tracepoint_data_object_tuple(
            name_string_reference_lower=0x05F327B0, name_string_reference_upper=0x0002
        )

        string_reference, is_dynamic = test_file._CalculateNameStringReference(
            tracepoint_data_object
        )
        self.assertEqual(string_reference, 0x105F327B0)
        self.assertFalse(is_dynamic)

        # TODO: improve tests

    def testCalculateProgramCounter(self):
        """Tests the _CalculateProgramCounter function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TraceV3File(output_writer=output_writer)

        tracepoint_data_object_tuple = collections.namedtuple(
            "tracepoint_data_object",
            [
                "large_offset_data",
                "large_shared_cache_data",
                "load_address_lower",
                "load_address_upper",
            ],
        )

        # TODO: improve tests

        tracepoint_data_object = tracepoint_data_object_tuple(
            large_offset_data=0x0001,
            large_shared_cache_data=0x0002,
            load_address_lower=0x05DFEBDB,
            load_address_upper=0,
        )

        program_counter = test_file._CalculateProgramCounter(
            tracepoint_data_object, 0x105DE1000
        )
        self.assertEqual(program_counter, 0x0001DBDB)

        tracepoint_data_object = tracepoint_data_object_tuple(
            large_offset_data=0x8008,
            large_shared_cache_data=0x0002,
            load_address_lower=0xECF707E9,
            load_address_upper=0,
        )

        program_counter = test_file._CalculateProgramCounter(tracepoint_data_object, 0)
        self.assertEqual(program_counter, 0x8008ECF707E9)

    # TODO: add tests for _FormatArrayOfStrings
    # TODO: add tests for _FormatArrayOfUUIDS

    def testReadCatalog(self):
        """Tests the _ReadCatalog function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TraceV3File(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(
            ["unified_logging", "0000000000000030.tracev3"]
        )
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            chunk_header = test_file._ReadChunkHeader(file_object, 0x000000E0)
            catalog = test_file._ReadCatalog(file_object, 0x000000F0, chunk_header)

        self.assertIsNotNone(catalog)

    def testReadChunkHeader(self):
        """Tests the _ReadChunkHeader function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TraceV3File(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(
            ["unified_logging", "0000000000000030.tracev3"]
        )
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            chunk_header = test_file._ReadChunkHeader(file_object, 0)

        self.assertIsNotNone(chunk_header)

    def testReadChunkSet(self):
        """Tests the _ReadChunkSet function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TraceV3File(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(
            ["unified_logging", "0000000000000030.tracev3"]
        )
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            chunk_header = test_file._ReadChunkHeader(file_object, 0x000001A8)
            test_file._ReadChunkSet(file_object, 0x000001B8, chunk_header, {})

    def testReadBacktraceData(self):
        """Tests the _ReadBacktraceData function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TraceV3File(output_writer=output_writer)

        backtrace_frames = test_file._ReadBacktraceData(
            0x1000, self._FIREHOSE_TRACEPOINT_BACKTRACE_DATA, 0
        )

        self.assertEqual(len(backtrace_frames), 15)

        self.assertEqual(
            backtrace_frames[0].image_identifier,
            uuid.UUID("4be71104-3c12-38bd-b2f8-2c1ed6a3fd8d"),
        )
        self.assertEqual(backtrace_frames[0].image_offset, 0x000E997E)

    def testReadFirehoseChunkData(self):
        """Tests the _ReadFirehoseChunkData function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TraceV3File(output_writer=output_writer)

        test_file._ReadFirehoseChunkData(
            self._FIREHOSE_CHUNK_DATA, len(self._FIREHOSE_CHUNK_DATA), 0, {}
        )

    def testReadFirehoseTracepointActivityData(self):
        """Tests the _ReadFirehoseTracepointActivityData function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TraceV3File(output_writer=output_writer)

        activity, _ = test_file._ReadFirehoseTracepointActivityData(
            0x01, 0x0213, self._FIREHOSE_TRACEPOINT_ACTIVITY_DATA, 0
        )

        self.assertIsNotNone(activity)
        self.assertEqual(activity.current_activity_identifier, 0x80000000000000E0)
        self.assertEqual(activity.process_identifier, 59)
        self.assertEqual(activity.other_activity_identifier, 0x80000000000000E0)
        self.assertEqual(activity.new_activity_identifier, 0x80000000000000E1)
        self.assertEqual(activity.load_address_lower, 0x00047E48)

        with self.assertRaises(errors.ParseError):
            test_file._ReadFirehoseTracepointActivityData(
                0x01, 0xFFFF, self._FIREHOSE_TRACEPOINT_ACTIVITY_DATA, 0
            )

    def testReadFirehoseTracepointLogData(self):
        """Tests the _ReadFirehoseTracepointLogData function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TraceV3File(output_writer=output_writer)

        log, _ = test_file._ReadFirehoseTracepointLogData(
            0x0602, self._FIREHOSE_TRACEPOINT_LOG_DATA, 0
        )

        self.assertIsNotNone(log)
        self.assertEqual(log.load_address_lower, 0x0003866C)
        self.assertEqual(log.sub_system_identifier, 6)
        self.assertEqual(log.ttl, 8)
        self.assertEqual(log.unknown1, 0x23)
        self.assertEqual(log.number_of_data_items, 1)

        with self.assertRaises(errors.ParseError):
            test_file._ReadFirehoseTracepointLogData(
                0xFFFF, self._FIREHOSE_TRACEPOINT_LOG_DATA, 0
            )

    def testReadFirehoseTracepointLossData(self):
        """Tests the _ReadFirehoseTracepointLossData function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TraceV3File(output_writer=output_writer)

        loss, _ = test_file._ReadFirehoseTracepointLossData(
            0x0000, self._FIREHOSE_TRACEPOINT_LOSS_DATA, 0
        )

        self.assertIsNotNone(loss)
        self.assertEqual(loss.start_time, 120691406)
        self.assertEqual(loss.end_time, 1458547349)
        self.assertEqual(loss.number_of_messages, 63)

        with self.assertRaises(errors.ParseError):
            test_file._ReadFirehoseTracepointLossData(
                0xFFFF, self._FIREHOSE_TRACEPOINT_LOSS_DATA, 0
            )

    def testReadFirehoseTracepointTraceData(self):
        """Tests the _ReadFirehoseTracepointTraceData function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TraceV3File(output_writer=output_writer)

        trace, _ = test_file._ReadFirehoseTracepointTraceData(
            0x0000, self._FIREHOSE_TRACEPOINT_TRACE_DATA1, 0
        )

        self.assertIsNotNone(trace)
        self.assertEqual(trace.load_address_lower, 0x0003F42B)
        self.assertEqual(trace.number_of_values, 0)

        trace, _ = test_file._ReadFirehoseTracepointTraceData(
            0x0000, self._FIREHOSE_TRACEPOINT_TRACE_DATA2, 0
        )

        self.assertIsNotNone(trace)
        self.assertEqual(trace.load_address_lower, 0x000121F6)
        self.assertEqual(trace.number_of_values, 2)

        with self.assertRaises(errors.ParseError):
            test_file._ReadFirehoseTracepointTraceData(
                0xFFFF, self._FIREHOSE_TRACEPOINT_TRACE_DATA1, 0
            )

    def testReadFirehoseTracepointTraceValuesData(self):
        """Tests the _ReadFirehoseTracepointTraceValuesData function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TraceV3File(output_writer=output_writer)

        trace, _ = test_file._ReadFirehoseTracepointTraceData(
            0x0000, self._FIREHOSE_TRACEPOINT_TRACE_DATA2, 0
        )

        self.assertIsNotNone(trace)

        string_formatter = unified_logging.StringFormatter()
        string_formatter.ParseFormatString("%#x: %d")

        values = test_file._ReadFirehoseTracepointTraceValuesData(
            trace, self._FIREHOSE_TRACEPOINT_TRACE_DATA2[4:], string_formatter
        )

        self.assertEqual(len(values), 2)
        self.assertEqual(values, ["0x7ffb4be160b0", "200"])

    def testReadHeaderChunk(self):
        """Tests the _ReadHeaderChunk function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TraceV3File(output_writer=output_writer)

        with io.BytesIO(self._HEADER_CHUNK_DATA) as file_object:
            header_chunk = test_file._ReadHeaderChunk(file_object, 0)

        self.assertIsNotNone(header_chunk)
        self.assertEqual(header_chunk.timebase_numerator, 125)
        self.assertEqual(header_chunk.timebase_denominator, 3)
        self.assertEqual(header_chunk.time_zone_offset, 300)

        self.assertEqual(header_chunk.continuous.sub_chunk_tag, 0x6100)

        self.assertEqual(header_chunk.system_information.sub_chunk_tag, 0x6101)
        self.assertEqual(header_chunk.system_information.build_version, "19D52")
        self.assertEqual(header_chunk.system_information.hardware_model, "J96AP")

        self.assertEqual(header_chunk.generation.sub_chunk_tag, 0x6102)
        self.assertEqual(
            header_chunk.generation.boot_identifier,
            uuid.UUID("a6ebc8e3-0a1c-40e8-93b9-da3a7f671d19"),
        )

        self.assertEqual(header_chunk.time_zone.sub_chunk_tag, 0x6103)
        self.assertEqual(
            header_chunk.time_zone.path, ("/var/db/timezone/zoneinfo/America/Toronto")
        )

    def testReadOversizeChunkData(self):
        """Tests the _ReadOversizeChunkData function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TraceV3File(output_writer=output_writer)

        oversize_chunk = test_file._ReadOversizeChunkData(
            self._OVERSIZE_CHUNK_DATA, len(self._OVERSIZE_CHUNK_DATA), 0
        )

        self.assertIsNotNone(oversize_chunk)
        self.assertEqual(oversize_chunk.proc_id_upper, 448859)
        self.assertEqual(oversize_chunk.proc_id_lower, 1344590)
        self.assertEqual(oversize_chunk.ttl, 2)
        self.assertEqual(oversize_chunk.unknown1, 0x00)
        self.assertEqual(oversize_chunk.unknown2, 0x0000)
        self.assertEqual(oversize_chunk.continuous_time, 100657858092023)
        self.assertEqual(oversize_chunk.data_reference, 44)
        self.assertEqual(oversize_chunk.data_size, 1049)
        self.assertEqual(oversize_chunk.private_data_size, 0)
        self.assertEqual(oversize_chunk.unknown3, 0x22)
        self.assertEqual(oversize_chunk.number_of_data_items, 2)

    def testReadSimpleDumpChunkData(self):
        """Tests the _ReadSimpleDumpChunkData function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TraceV3File(
            error_on_warning=False, output_writer=output_writer
        )

        log_entries = list(
            test_file._ReadSimpleDumpChunkData(
                self._SIMPLEDUMP_CHUNK_DATA, len(self._SIMPLEDUMP_CHUNK_DATA), 0
            )
        )

        self.assertEqual(len(log_entries), 1)

        log_entry = log_entries[0]
        self.assertEqual(len(log_entry.backtrace_frames), 1)
        # Not set due to test without catalog.
        self.assertIsNone(log_entry.boot_identifier)
        self.assertEqual(
            log_entry.event_message, ("Skipping boot-task: restore-datapartition")
        )
        self.assertEqual(log_entry.event_type, "logEvent")
        self.assertEqual(log_entry.mach_timestamp, 567448911)
        self.assertEqual(log_entry.message_type, "Default")
        # Not set due to test without catalog.
        self.assertEqual(log_entry.process_identifier, 0)
        self.assertIsNone(log_entry.process_image_identifier)
        self.assertIsNone(log_entry.process_image_path)
        self.assertEqual(
            log_entry.sender_image_identifier,
            uuid.UUID("1d625353-a9fa-3ec9-94c0-b2952315b2d2"),
        )
        self.assertIsNone(log_entry.sender_image_path)
        self.assertEqual(log_entry.sender_program_counter, 230724)
        self.assertEqual(log_entry.sub_system, "")
        self.assertEqual(log_entry.thread_identifier, 1887)
        # Not converted due to test without catalog.
        self.assertEqual(log_entry.timestamp, 567448911)
        self.assertEqual(log_entry.trace_identifier, 0)

    def testReadStateDumpChunkData(self):
        """Tests the _ReadStateDumpChunkData function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TraceV3File(
            error_on_warning=False, output_writer=output_writer
        )

        log_entries = list(
            test_file._ReadStateDumpChunkData(
                self._STATEDUMP_CHUNK_DATA, len(self._STATEDUMP_CHUNK_DATA), 0
            )
        )

        self.assertEqual(len(log_entries), 1)

        log_entry = log_entries[0]
        self.assertEqual(log_entry.activity_identifier, 15389225)
        self.assertEqual(len(log_entry.backtrace_frames), 1)
        # Not set due to test without catalog.
        self.assertIsNone(log_entry.boot_identifier)
        self.assertEqual(log_entry.event_message, "")
        self.assertEqual(log_entry.event_type, "stateEvent")
        self.assertEqual(log_entry.mach_timestamp, 100662123537283)
        # Not set due to test without catalog.
        self.assertEqual(log_entry.process_identifier, 0)
        self.assertIsNone(log_entry.process_image_identifier)
        self.assertIsNone(log_entry.process_image_path)
        self.assertEqual(
            log_entry.sender_image_identifier,
            uuid.UUID("081b5e9e-59ea-39cd-83c9-eedb68a84076"),
        )
        self.assertIsNone(log_entry.sender_image_path)
        # Not converted due to test without catalog.
        self.assertEqual(log_entry.timestamp, 100662123537283)
        self.assertEqual(log_entry.trace_identifier, 0)

    def testReadFileObject(self):
        """Tests the ReadFileObject function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TraceV3File(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(
            ["unified_logging", "0000000000000030.tracev3"]
        )
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)
        test_file.Close()


class UUIDTextFileTest(test_lib.BaseTestCase):
    """Apple Unified Logging and Activity Tracing (uuidtext) file tests."""

    # pylint: disable=protected-access

    def testReadFileFooter(self):
        """Tests the _ReadFileFooter function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.UUIDTextFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(
            ["unified_logging", "uuidtext", "22", "0D3C2953A33917B333DD8366AC25F2"]
        )
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            file_footer = test_file._ReadFileFooter(file_object, 0x00000010)

        self.assertIsNotNone(file_footer)
        self.assertEqual(file_footer.image_path, "/usr/libexec/lsd")

    def testReadFileHeader(self):
        """Tests the _ReadFileHeader function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.UUIDTextFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(
            ["unified_logging", "uuidtext", "22", "0D3C2953A33917B333DD8366AC25F2"]
        )
        self._SkipIfPathNotExists(test_file_path)

        with open(test_file_path, "rb") as file_object:
            file_header = test_file._ReadFileHeader(file_object)

        self.assertIsNotNone(file_header)
        self.assertEqual(file_header.major_format_version, 2)
        self.assertEqual(file_header.minor_format_version, 1)
        self.assertEqual(file_header.number_of_entries, 0)

    def testReadString(self):
        """Tests the _ReadString function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.UUIDTextFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(
            ["unified_logging", "uuidtext", "00", "7EF56328D53A78B59CCCE3E3189F57"]
        )
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)

        try:
            string = test_file._ReadString(test_file._file_object, 0x00000018)
        finally:
            test_file.Close()

        self.assertEqual(string, "system.install.apple-software")

    def testGetImagePath(self):
        """Tests the GetImagePath function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.UUIDTextFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(
            ["unified_logging", "uuidtext", "22", "0D3C2953A33917B333DD8366AC25F2"]
        )
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)

        try:
            image_path = test_file.GetImagePath()
        finally:
            test_file.Close()

        self.assertEqual(image_path, "/usr/libexec/lsd")

    def testGetString(self):
        """Tests the GetString function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.UUIDTextFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(
            ["unified_logging", "uuidtext", "00", "7EF56328D53A78B59CCCE3E3189F57"]
        )
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)

        try:
            string = test_file.GetString(0x00005591)
        finally:
            test_file.Close()

        self.assertEqual(string, "system.install.apple-software")

    def testReadFileObject(self):
        """Tests the ReadFileObject function."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.UUIDTextFile(output_writer=output_writer)

        test_file_path = self._GetTestFilePath(
            ["unified_logging", "uuidtext", "22", "0D3C2953A33917B333DD8366AC25F2"]
        )
        self._SkipIfPathNotExists(test_file_path)

        test_file.Open(test_file_path)
        test_file.Close()


_BOOT_IDENTIFIER = uuid.UUID("00000000-1111-2222-3333-444444444444")
_MAIN_UUID = uuid.UUID("aaaaaaaa-0000-0000-0000-000000000001")
_DSC_UUID = uuid.UUID("bbbbbbbb-0000-0000-0000-000000000002")
_LIBRARY_UUID = uuid.UUID("cccccccc-0000-0000-0000-000000000003")
_IMAGE_UUID = uuid.UUID("dddddddd-0000-0000-0000-000000000004")

# The offset of the strings of the uuidtext files and shared-cache ranges.
_STRINGS_OFFSET = 0x1000
_STRINGS = b"value %d and %s\x00plain\x00name\x00"
_PLAIN_OFFSET = _STRINGS_OFFSET + 16
_NAME_OFFSET = _STRINGS_OFFSET + 22

_TIMESYNC_FILENAME = "0000000000000001.timesync"


def _Pad(data):
    """Pads data with zero bytes to a multiple of 8 bytes.

    Args:
      data (bytes): data.

    Returns:
      bytes: padded data.
    """
    return data.ljust((len(data) + 7) & ~7, b"\x00")


def _CreateUUIDTextFile(image_path, major_version=2):
    """Creates uuidtext file data.

    Args:
      image_path (bytes): image path.
      major_version (Optional[int]): major format version.

    Returns:
      bytes: file data.
    """
    header = struct.pack(
        "<4sIIIII",
        b"\x99\x88\x77\x66",
        major_version,
        1,
        1,
        _STRINGS_OFFSET,
        len(_STRINGS),
    )
    return header + _STRINGS + image_path + b"\x00"


def _CreateDSCFile(signature=b"hcsd", major_version=2):
    """Creates shared-cache strings (dsc) file data.

    Args:
      signature (Optional[bytes]): file signature.
      major_version (Optional[int]): major format version.

    Returns:
      bytes: file data.
    """
    strings_offset = 16 + 24 + 32
    path_offset = strings_offset + len(_STRINGS)
    header = struct.pack("<4sHHII", signature, major_version, 0, 1, 1)
    range_descriptor = struct.pack(
        "<QIIQ", _STRINGS_OFFSET, strings_offset, len(_STRINGS), 0
    )
    uuid_descriptor = struct.pack(
        "<QI16sI", 0x100000, 0x1000, _IMAGE_UUID.bytes, path_offset
    )
    return b"".join(
        [header, range_descriptor, uuid_descriptor, _STRINGS, b"/dsc/image\x00"]
    )


def _CreateTimesyncBootRecord(boot_identifier=_BOOT_IDENTIFIER):
    """Creates a timesync boot record.

    Args:
      boot_identifier (Optional[uuid.UUID]): boot identifier.

    Returns:
      bytes: record data.
    """
    return struct.pack(
        "<2sHI16sIIqiI",
        b"\xb0\xbb",
        48,
        0,
        boot_identifier.bytes,
        1,
        1,
        5000000,
        0,
        0,
    )


def _CreateTimesyncSyncRecord(kernel_time, timestamp):
    """Creates a timesync sync record.

    Args:
      kernel_time (int): kernel time.
      timestamp (int): timestamp.

    Returns:
      bytes: record data.
    """
    return struct.pack("<2sHIQqiI", b"Ts", 32, 0, kernel_time, timestamp, 0, 0)


def _CreateChunk(chunk_tag, data):
    """Creates a chunk, including its header and alignment padding.

    Args:
      chunk_tag (int): chunk tag.
      data (bytes): chunk data.

    Returns:
      bytes: chunk.
    """
    return _Pad(struct.pack("<IIQ", chunk_tag, 0, len(data)) + data)


def _CreateHeaderChunk(flags=1):
    """Creates a header chunk.

    Args:
      flags (Optional[int]): header flags.

    Returns:
      bytes: chunk.
    """
    data = struct.pack("<IIQiIIiII", 1, 1, 10, 2, 0, 0, 0, 0, flags)
    data += struct.pack("<IIQ", 0x6100, 8, 20)
    data += struct.pack("<IIII16s32s", 0x6101, 56, 0, 0, b"build", b"model")
    data += struct.pack("<II16sII", 0x6102, 24, _BOOT_IDENTIFIER.bytes, 1, 0)
    data += struct.pack("<II48s", 0x6103, 48, b"/UTC")
    return _CreateChunk(0x1000, data)


def _CreateCatalogChunk(process_entries=1):
    """Creates a catalog chunk with the process information entry 1@2.

    Args:
      process_entries (Optional[int]): number of times the process information entry is
          stored.

    Returns:
      bytes: chunk.
    """
    uuids = _MAIN_UUID.bytes + _DSC_UUID.bytes + _LIBRARY_UUID.bytes
    strings = b"subsystem\x00category\x00"

    entry = struct.pack(
        "<HHhhQIIIIII",
        0,
        0,
        0,
        1,
        1,
        2,
        321,
        501,
        0,
        1,
        0,
    )
    # A single UUID entry that covers load addresses 0x2000 up to 0x3000.
    entry += struct.pack("<IIHIH", 0x1000, 0, 2, 0x2000, 0)
    entry += struct.pack("<IIHHH", 1, 0, 7, 0, 10)
    entry = _Pad(entry)

    sub_chunk = _Pad(struct.pack("<QQIIIHIH", 1000, 2000, 0, 0x100, 1, 0, 1, 0))

    header = struct.pack(
        "<HHHHH6sQ",
        len(uuids),
        len(uuids) + len(strings),
        process_entries,
        0,
        1,
        b"",
        1500,
    )
    return _CreateChunk(
        0x600B, header + uuids + strings + entry * process_entries + sub_chunk
    )


def _CreateChunkSetChunk(chunks, compressed=False, marker=b"bv4$"):
    """Creates a chunk set chunk.

    Args:
      chunks (list[bytes]): chunks inside the chunk set.
      compressed (Optional[bool]): True if the chunks should be LZ4 compressed.
      marker (Optional[bytes]): end of LZ4 block marker.

    Returns:
      bytes: chunk.
    """
    data = b"".join(chunks)
    if compressed:
        compressed_data = lz4.block.compress(data, store_size=False)
        block = struct.pack("<4sII", b"bv41", len(data), len(compressed_data))
        block += compressed_data
    else:
        block = struct.pack("<4sI", b"bv4-", len(data)) + data

    return _CreateChunk(0x600D, block + marker)


def _CreateDataItem(value_type, data):
    """Creates a data item with inline data.

    Args:
      value_type (int): value type.
      data (bytes): value data.

    Returns:
      bytes: data item.
    """
    return struct.pack("<BB", value_type, len(data)) + data


def _CreateRangeDataItem(value_type, offset, size):
    """Creates a data item that refers to a range of the values data.

    Args:
      value_type (int): value type.
      offset (int): offset of the value in the values data.
      size (int): size of the value.

    Returns:
      bytes: data item.
    """
    return struct.pack("<BBHH", value_type, 4, offset, size)


def _CreateLogData(fields=b"", data_items=(), values_data=b"", load_address=0x100):
    """Creates firehose tracepoint log data.

    Args:
      fields (Optional[bytes]): optional fields that follow the load address.
      data_items (Optional[list[bytes]]): data items.
      values_data (Optional[bytes]): values data.
      load_address (Optional[int]): lower part of the load address.

    Returns:
      bytes: log data.
    """
    return b"".join(
        [
            struct.pack("<I", load_address),
            fields,
            struct.pack("<BB", 0, len(data_items)),
            *data_items,
            values_data,
        ]
    )


def _CreateTracepoint(
    record_type, log_type, flags, data, string_reference=_PLAIN_OFFSET, time=100
):
    """Creates a firehose tracepoint.

    Args:
      record_type (int): record type.
      log_type (int): log type.
      flags (int): flags.
      data (bytes): tracepoint data.
      string_reference (Optional[int]): string reference.
      time (Optional[int]): lower part of the continuous time delta.

    Returns:
      bytes: tracepoint, including alignment padding.
    """
    header = struct.pack(
        "<BBHIQIHH",
        record_type,
        log_type,
        flags,
        string_reference,
        99,
        time,
        0,
        len(data),
    )
    return _Pad(header + data)


def _CreateFirehoseChunk(tracepoints, private_data=b"", proc_id_lower=2):
    """Creates a firehose chunk.

    Args:
      tracepoints (list[bytes]): tracepoints.
      private_data (Optional[bytes]): private data.
      proc_id_lower (Optional[int]): lower part of the process identifier.

    Returns:
      bytes: chunk.
    """
    data = b"".join(tracepoints)
    private_data_virtual_offset = 0
    if private_data:
        private_data_virtual_offset = 4096 - len(private_data)

    header = struct.pack(
        "<QIBBHHHHBBQ",
        1,
        proc_id_lower,
        0,
        0,
        0,
        32 + len(data),
        private_data_virtual_offset,
        0,
        0,
        0,
        1000,
    )
    return _CreateChunk(0x6001, header + data + private_data)


def _CreateOversizeChunk():
    """Creates an oversize chunk with data reference 5 of process 1@2.

    Returns:
      bytes: chunk.
    """
    data_items = _CreateRangeDataItem(0x22, 0, 4)
    # The data size is that of the values data that follows the data items.
    header = struct.pack("<QIBBHQIHHBB", 1, 2, 0, 0, 0, 0, 5, 4, 0, 0, 1)
    return _CreateChunk(0x6002, header + data_items + b"big\x00" + b"tail")


def _CreateSimpleDumpChunk(proc_id_lower=2):
    """Creates a SimpleDump chunk.

    Args:
      proc_id_lower (Optional[int]): lower part of the process identifier.

    Returns:
      bytes: chunk.
    """
    header = struct.pack(
        "<QIBBHQQQ16s16sIII",
        1,
        proc_id_lower,
        0,
        0x10,
        0,
        200,
        88,
        0x40,
        _IMAGE_UUID.bytes,
        _DSC_UUID.bytes,
        0,
        4,
        6,
    )
    return _CreateChunk(0x6004, header + b"sub\x00" + b"dumped" + b"end")


def _CreateStateDumpChunk(
    proc_id_lower=2, library=b"location", decoder=b"CLClientAuthorizationStatus"
):
    """Creates a StateDump chunk.

    Args:
      proc_id_lower (Optional[int]): lower part of the process identifier.
      library (Optional[bytes]): name of the decoder library.
      decoder (Optional[bytes]): name of the decoder type.

    Returns:
      bytes: chunk.
    """
    header = struct.pack(
        "<QIBBHQQ16sII64s64s64s",
        1,
        proc_id_lower,
        0,
        0,
        0,
        300,
        0,
        _IMAGE_UUID.bytes,
        3,
        4,
        library,
        decoder,
        b"State",
    )
    return _CreateChunk(0x6003, header + struct.pack("<I", 2) + b"end")


def _WriteFile(path, data):
    """Writes a file, creating its parent directories.

    Args:
      path (str): path of the file.
      data (bytes): file data.
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as file_object:
        file_object.write(data)


def _WriteSupportFiles(strings_path, timesync_path):
    """Writes the uuidtext, shared-cache strings and timesync files.

    Args:
      strings_path (str): path of the directory with the uuidtext and dsc files.
      timesync_path (str): path of the directory with the timesync files.
    """
    for identifier, image_path in (
        (_MAIN_UUID, b"/bin/main"),
        (_LIBRARY_UUID, b"/lib/library"),
    ):
        name = identifier.hex.upper()
        _WriteFile(
            os.path.join(strings_path, name[:2], name[2:]),
            _CreateUUIDTextFile(image_path),
        )

    _WriteFile(
        os.path.join(strings_path, "dsc", _DSC_UUID.hex.upper()), _CreateDSCFile()
    )
    # A file without the .timesync extension is not read.
    _WriteFile(os.path.join(timesync_path, "ignored.txt"), _CreateTimesyncBootRecord())
    _WriteFile(
        os.path.join(timesync_path, _TIMESYNC_FILENAME),
        b"".join(
            [
                _CreateTimesyncBootRecord(boot_identifier=_IMAGE_UUID),
                _CreateTimesyncBootRecord(),
                _CreateTimesyncSyncRecord(1000, 6000000),
                _CreateTimesyncSyncRecord(1150, 7000000),
                # Records of another boot are ignored.
                _CreateTimesyncBootRecord(boot_identifier=_MAIN_UUID),
                _CreateTimesyncSyncRecord(1160, 8000000),
            ]
        ),
    )


class TraceV3LogEntriesTest(test_lib.BaseTestCase):
    """Tests reading log entries from a synthetic log archive."""

    # pylint: disable=protected-access

    def _ReadLogEntries(
        self,
        chunks,
        debug=False,
        error_on_warning=True,
        header_chunk=None,
        layout="logarchive",
        test_class=unified_logging.TraceV3File,
    ):
        """Reads the log entries of a tracev3 file in a temporary directory.

        Args:
          chunks (list[bytes]): chunks that follow the header chunk.
          debug (Optional[bool]): True if debug information should be written.
          error_on_warning (Optional[bool]): True if warnings are errors.
          header_chunk (Optional[bytes]): header chunk, where None represents the
              default header chunk.
          layout (Optional[str]): directory layout: "logarchive", "no_timesync",
              "diagnostics" or "bare".
          test_class (Optional[type]): tracev3 file class.

        Returns:
          tuple[list[LogEntry], str]: log entries and debug output.
        """
        output_writer = test_lib.TestOutputWriter()
        test_file = test_class(
            debug=debug,
            error_on_warning=error_on_warning,
            file_system_helper=test_lib.TestFileSystemHelper(),
            output_writer=output_writer,
        )
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp_directory:
            if layout in ("logarchive", "no_timesync"):
                base_path = os.path.join(temp_directory, "test.logarchive")
                path = os.path.join(base_path, "Persist", "1.tracev3")
                timesync_path = os.path.join(base_path, "timesync")
                _WriteSupportFiles(base_path, timesync_path)
                if layout == "no_timesync":
                    # Only a file without the .timesync extension remains.
                    os.remove(os.path.join(timesync_path, _TIMESYNC_FILENAME))

            elif layout == "diagnostics":
                base_path = os.path.join(temp_directory, "db")
                path = os.path.join(base_path, "diagnostics", "Persist", "1.tracev3")
                _WriteSupportFiles(
                    os.path.join(base_path, "uuidtext"),
                    os.path.join(base_path, "diagnostics", "timesync"),
                )

            else:
                path = os.path.join(temp_directory, "a", "b", "c", "1.tracev3")

            header_chunk = header_chunk or _CreateHeaderChunk()
            _WriteFile(path, header_chunk + b"".join(chunks))

            test_file.Open(path)
            try:
                log_entries = list(test_file.ReadLogEntries())
            finally:
                test_file.Close()

        return log_entries, "".join(output_writer.output)

    def _CreateLogChunks(self):
        """Creates chunks with firehose tracepoints of various kinds.

        Returns:
          list[bytes]: chunks.
        """
        private_data = b"secret\x00\x00"

        # Strings in the uuidtext file of the main image, with current activity,
        # private data range, sub system, TTL and private values.
        private_log = _CreateTracepoint(
            0x04,
            0x01,
            0x0001 | 0x0002 | 0x0100 | 0x0200 | 0x0400,
            struct.pack("<Q", 11)
            + struct.pack("<HHIHB", 4096 - len(private_data), 8, 0x100, 7, 14)
            + struct.pack("<BB", 0, 2)
            + _CreateDataItem(0x00, struct.pack("<i", 5))
            + _CreateRangeDataItem(0x21, 0, 7),
            string_reference=_STRINGS_OFFSET,
        )
        # Strings in the shared-cache strings file, with a precision, a missing
        # private value and binary data.
        shared_log = _CreateTracepoint(
            0x04,
            0x00,
            0x0004,
            _CreateLogData(
                data_items=[
                    _CreateDataItem(0x10, struct.pack("<I", 3)),
                    _CreateDataItem(0x01, b""),
                    _CreateRangeDataItem(0x32, 0, 3),
                ],
                values_data=b"bin",
            ),
            string_reference=_STRINGS_OFFSET,
        )
        # Dynamic strings with an oversize data reference.
        oversize_log = _CreateTracepoint(
            0x04,
            0x02,
            0x000C | 0x0800,
            struct.pack("<IHBBB", 0x100, 0, 5, 0, 0),
            string_reference=0x80000000 | 0x100010,
        )
        # Strings by load address with a backtrace.
        backtrace_data = struct.pack(
            "<HBBBB16sIIBB", 0, 0, 1, 2, 0, _IMAGE_UUID.bytes, 0x11, 0x22, 0, 0xFF
        )
        backtrace_log = _CreateTracepoint(
            0x04,
            0x10,
            0x0008 | 0x1000,
            struct.pack("<IHBB", 0x2100, 0, 0, 0) + backtrace_data,
        )
        # Strings by uuidtext file identifier.
        identifier_log = _CreateTracepoint(
            0x04,
            0x11,
            0x000A,
            _CreateLogData(fields=_LIBRARY_UUID.bytes),
        )
        activity = _CreateTracepoint(
            0x02,
            0x01,
            0x0001 | 0x0002 | 0x0200,
            struct.pack("<QQQI", 11, 12, (1 << 63) | 13, 0x100) + b"\x00\x00",
        )
        signpost = _CreateTracepoint(
            0x06,
            0x81,
            0x0002 | 0x8000,
            struct.pack("<IQIBB", 0x100, 77, _NAME_OFFSET, 0, 0),
        )
        unnamed_signpost = _CreateTracepoint(
            0x06,
            0x42,
            0x0002,
            struct.pack("<IQBB", 0x100, 78, 0, 0),
        )
        trace = _CreateTracepoint(
            0x03,
            0x00,
            0x0002,
            struct.pack("<IiIBBB", 0x100, 42, 0x61, 4, 4, 2),
            string_reference=_STRINGS_OFFSET,
        )
        empty_trace = _CreateTracepoint(
            0x03, 0x00, 0x0002, struct.pack("<IB", 0x100, 0)
        )
        unused = _CreateTracepoint(0x00, 0x00, 0, b"")
        loss = _CreateTracepoint(0x07, 0x00, 0, struct.pack("<QQQ", 500, 1200, 3))

        return [
            _CreateCatalogChunk(),
            _CreateChunkSetChunk(
                [
                    _CreateOversizeChunk(),
                    _CreateFirehoseChunk([private_log], private_data=private_data),
                    _CreateFirehoseChunk(
                        [
                            unused,
                            shared_log,
                            oversize_log,
                            backtrace_log,
                            identifier_log,
                            activity,
                            signpost,
                            unnamed_signpost,
                            trace,
                            empty_trace,
                            loss,
                        ]
                    ),
                    _CreateChunk(0x9999, b"other"),
                ],
                compressed=True,
            ),
            _CreateChunkSetChunk([_CreateStateDumpChunk(), _CreateSimpleDumpChunk()]),
        ]

    def testReadLogEntries(self):
        """Tests the ReadLogEntries function."""
        log_entries, output = self._ReadLogEntries(self._CreateLogChunks(), debug=True)

        self.assertEqual(
            [log_entry.event_type for log_entry in log_entries],
            [
                "timesyncEvent",
                "timesyncEvent",
                "timesyncEvent",
                "logEvent",
                "logEvent",
                "logEvent",
                "logEvent",
                "logEvent",
                "activityCreateEvent",
                "signpostEvent",
                "signpostEvent",
                "traceEvent",
                "traceEvent",
                "lossEvent",
                "stateEvent",
                "logEvent",
            ],
        )
        self.assertEqual(
            log_entries[0].event_message,
            f"=== system boot: {str(_BOOT_IDENTIFIER).upper():s}",
        )
        self.assertEqual(log_entries[0].timestamp, 5000000)
        self.assertEqual(log_entries[1].mach_timestamp, 1000)
        self.assertEqual(log_entries[2].timestamp, 7000000)

        private_log = log_entries[3]
        self.assertEqual(private_log.event_message, "value 5 and secret")
        self.assertEqual(private_log.activity_identifier, 11)
        self.assertEqual(private_log.category, "category")
        self.assertEqual(private_log.sub_system, "subsystem")
        self.assertEqual(private_log.message_type, "Info")
        self.assertEqual(private_log.process_identifier, 321)
        self.assertEqual(private_log.process_image_path, "/bin/main")
        self.assertEqual(private_log.process_image_identifier, _MAIN_UUID)
        self.assertEqual(private_log.sender_image_path, "/bin/main")
        self.assertEqual(private_log.ttl, 14)
        # The continuous time is 1100, after the first sync record.
        self.assertEqual(private_log.mach_timestamp, 1100)
        self.assertEqual(private_log.timestamp, 6000100)

        shared_log = log_entries[4]
        self.assertEqual(shared_log.format_string, "value %d and %s")
        self.assertEqual(shared_log.sender_image_path, "/dsc/image")
        self.assertEqual(shared_log.sender_image_identifier, _IMAGE_UUID)

        oversize_log = log_entries[5]
        self.assertEqual(oversize_log.event_message, "big")

        backtrace_log = log_entries[6]
        self.assertEqual(backtrace_log.event_message, "plain")
        self.assertEqual(backtrace_log.sender_image_path, "/lib/library")
        self.assertEqual(backtrace_log.sender_program_counter, 0x100)
        self.assertEqual(
            [
                (frame.image_identifier, frame.image_offset)
                for frame in backtrace_log.backtrace_frames
            ],
            [(_IMAGE_UUID, 0x11), (uuid.UUID(int=0), 0x22)],
        )

        self.assertEqual(log_entries[7].sender_image_path, "/lib/library")
        self.assertEqual(log_entries[7].message_type, "Fault")

        activity = log_entries[8]
        self.assertEqual(activity.activity_identifier, 13)
        self.assertEqual(activity.creator_activity_identifier, 11)
        self.assertEqual(activity.parent_activity_identifier, 12)

        signpost = log_entries[9]
        self.assertEqual(signpost.signpost_identifier, 77)
        self.assertEqual(signpost.signpost_name, "name")
        self.assertEqual(signpost.signpost_scope, "process")
        self.assertEqual(signpost.signpost_type, "begin")
        self.assertIsNone(log_entries[10].signpost_name)
        self.assertEqual(log_entries[10].signpost_scope, "thread")

        self.assertEqual(log_entries[11].event_message, "value 42 and a")

        loss = log_entries[13]
        self.assertEqual(loss.loss_count, 3)
        self.assertEqual(loss.loss_start_mach_timestamp, 500)
        self.assertEqual(loss.loss_start_timestamp, 5000500)
        self.assertEqual(loss.loss_end_timestamp, 7000050)
        self.assertEqual(
            loss.event_message,
            "lost >=3 unreliable messages from 500-1200 (Mach continuous exact "
            "start-approx. end)",
        )

        state_dump = log_entries[14]
        self.assertEqual(state_dump.event_message.split("\n")[0], "State")
        self.assertEqual(state_dump.process_identifier, 321)

        simple_dump = log_entries[15]
        self.assertEqual(simple_dump.event_message, "dumped")
        self.assertEqual(simple_dump.sub_system, "sub")
        self.assertEqual(simple_dump.message_type, "Error")
        self.assertEqual(simple_dump.thread_identifier, 88)
        self.assertEqual(simple_dump.sender_program_counter, 0x40)

        self.assertIn("Identifier: 7, Sub system: subsystem", output)
        self.assertIn("Catalog sub chunks data", output)
        self.assertIn("Private data", output)
        self.assertIn("Trailing Oversize chunk data", output)
        self.assertIn("Trailing StateDump chunk data", output)
        self.assertIn("Trailing SimpleDump chunk data", output)

    def testReadLogEntriesWithOtherLayouts(self):
        """Tests the ReadLogEntries function with other directory layouts."""
        log_entries, _ = self._ReadLogEntries(
            self._CreateLogChunks(), layout="diagnostics"
        )
        self.assertEqual(log_entries[3].event_message, "value 5 and secret")
        self.assertEqual(log_entries[3].timestamp, 6000100)

        # Without timesync files the header values are used.
        log_entries, _ = self._ReadLogEntries(
            self._CreateLogChunks(), layout="no_timesync"
        )
        self.assertEqual(log_entries[0].event_type, "logEvent")
        self.assertEqual(log_entries[0].timestamp, 2000000000 + 1100)
        self.assertEqual(log_entries[0].event_message, "value 5 and secret")

        # Without uuidtext files there are also no strings.
        log_entries, _ = self._ReadLogEntries(self._CreateLogChunks(), layout="bare")
        self.assertEqual(log_entries[0].event_type, "logEvent")
        self.assertEqual(log_entries[0].timestamp, 2000000000 + 1100)
        self.assertIsNone(log_entries[0].process_image_path)
        self.assertEqual(log_entries[0].event_message, "")

    def testReadLogEntriesWithSmallCaches(self):
        """Tests the ReadLogEntries function when cached values are removed."""

        class TestTraceV3File(unified_logging.TraceV3File):
            """Tracev3 file with small caches."""

            _MAXIMUM_CACHED_FILES = 1
            _MAXIMUM_CACHED_IMAGE_VALUES = 1

        tracepoints = [
            _CreateTracepoint(0x04, 0, flags, _CreateLogData(fields=fields))
            for flags, fields in (
                (0x0004, b""),
                (0x000C, struct.pack("<H", 0)),
                (0x0002, b""),
                (0x000A, _LIBRARY_UUID.bytes),
                (0x000A, _MAIN_UUID.bytes),
                (0x000A, _IMAGE_UUID.bytes),
                (0x000A, _LIBRARY_UUID.bytes),
            )
        ]
        chunks = [
            _CreateCatalogChunk(),
            _CreateChunkSetChunk([_CreateFirehoseChunk(tracepoints)]),
        ]
        log_entries, _ = self._ReadLogEntries(chunks, test_class=TestTraceV3File)

        self.assertEqual(
            [log_entry.event_message for log_entry in log_entries[3:]],
            # The uuidtext file of the sixth tracepoint does not exist.
            ["plain", "plain", "plain", "plain", "plain", "", "plain"],
        )

    def testReadLogEntriesWithUnresolvedStrings(self):
        """Tests the ReadLogEntries function with strings that are not found."""
        tracepoints = [
            # No UUID entry covers the load address.
            _CreateTracepoint(
                0x04,
                0,
                0x0008,
                _CreateLogData(fields=struct.pack("<H", 1), load_address=0x2000),
            ),
            # The string reference is out of bounds of the uuidtext file.
            _CreateTracepoint(
                0x04, 0, 0x0002, _CreateLogData(), string_reference=0x9000
            ),
            # The large offset does not match the large shared-cache data.
            _CreateTracepoint(
                0x04,
                0,
                0x000C | 0x0020,
                _CreateLogData(fields=struct.pack("<HH", 3, 4)),
            ),
            # The large offset matches the large shared-cache data.
            _CreateTracepoint(
                0x04,
                0,
                0x000C | 0x0020,
                _CreateLogData(fields=struct.pack("<HH", 2, 4)),
                string_reference=_PLAIN_OFFSET + 1,
            ),
            # Only a large offset.
            _CreateTracepoint(
                0x04,
                0,
                0x0002 | 0x0020,
                _CreateLogData(fields=struct.pack("<H", 1)),
            ),
        ]
        chunks = [
            _CreateCatalogChunk(),
            _CreateChunkSetChunk([_CreateFirehoseChunk(tracepoints)]),
        ]
        log_entries, output = self._ReadLogEntries(chunks, debug=True)
        log_entries = log_entries[3:]

        self.assertEqual(
            log_entries[0].event_message,
            "<compose failure [missing precomposed log]>",
        )
        self.assertIsNone(log_entries[0].format_string)
        self.assertEqual(log_entries[1].event_message, "")
        self.assertEqual(log_entries[2].sender_image_path, "")
        self.assertEqual(log_entries[2].sender_image_identifier, _DSC_UUID)
        self.assertEqual(log_entries[2].sender_program_counter, (3 << 32) | 0x100)
        self.assertEqual(log_entries[3].sender_program_counter, (4 << 31) | 0x100)
        # The string is out of bounds, so the large offset becomes the text offset.
        self.assertEqual(log_entries[4].sender_program_counter, 0x100)
        self.assertIn("Large offset data mismatch", output)

    def testReadLogEntriesWithMissingProcessInformation(self):
        """Tests the ReadLogEntries function with unknown processes."""
        tracepoint = _CreateTracepoint(0x04, 0, 0x0002, _CreateLogData())
        chunks = [
            _CreateCatalogChunk(),
            _CreateChunkSetChunk([_CreateFirehoseChunk([tracepoint], proc_id_lower=3)]),
        ]
        with self.assertRaisesRegex(errors.ParseError, "entry: 1@3"):
            self._ReadLogEntries(chunks)

        chunks = [
            _CreateCatalogChunk(),
            _CreateChunkSetChunk(
                [
                    _CreateStateDumpChunk(proc_id_lower=3, decoder=b"bogus"),
                    _CreateSimpleDumpChunk(proc_id_lower=3),
                ]
            ),
        ]
        with self.assertRaisesRegex(errors.ParseError, "entry: 1@3"):
            self._ReadLogEntries(chunks)

        with contextlib.redirect_stdout(io.StringIO()) as output:
            log_entries, _ = self._ReadLogEntries(chunks, error_on_warning=False)

        self.assertEqual(output.getvalue().count("[WARNING]"), 2)
        self.assertEqual(
            log_entries[3].event_message,
            "State\n<decode: unsupported decoder: location:bogus>",
        )
        self.assertEqual(log_entries[3].process_identifier, 0)
        self.assertEqual(log_entries[4].process_identifier, 0)

    def testReadLogEntriesWithInvalidData(self):
        """Tests the ReadLogEntries function with invalid data."""
        log_data = _CreateLogData()
        for tracepoint, error_message in (
            (_CreateTracepoint(0x05, 0, 0, b""), "record type: 0x05"),
            (_CreateTracepoint(0x02, 0x02, 0, b""), "log type: 0x02"),
            (_CreateTracepoint(0x03, 0x01, 0, b""), "log type: 0x01"),
            (_CreateTracepoint(0x04, 0x03, 0, b""), "log type: 0x03"),
            (_CreateTracepoint(0x06, 0x00, 0, b""), "log type: 0x00"),
            (_CreateTracepoint(0x07, 0x01, 0, b""), "log type: 0x01"),
            (_CreateTracepoint(0x02, 0x01, 0x8000, b""), "flags: 0x8000"),
            (_CreateTracepoint(0x03, 0x00, 0x0004, b""), "flags: 0x0004"),
            (_CreateTracepoint(0x04, 0x00, 0x8000, b""), "flags: 0x8000"),
            (_CreateTracepoint(0x06, 0x40, 0x1000, b""), "flags: 0x1000"),
            (_CreateTracepoint(0x07, 0x00, 0x0001, b""), "flags: 0x0001"),
            (
                _CreateTracepoint(0x04, 0, 0, log_data),
                "strings file type: 0x0000",
            ),
            (
                _CreateTracepoint(0x03, 0, 0x0002, struct.pack("<IBBB", 0, 0, 3, 1)),
                "value size: 3",
            ),
        ):
            chunks = [
                _CreateCatalogChunk(),
                _CreateChunkSetChunk([_CreateFirehoseChunk([tracepoint])]),
            ]
            with self.assertRaisesRegex(errors.ParseError, error_message):
                self._ReadLogEntries(chunks)

        tracepoint = _CreateTracepoint(
            0x04,
            0,
            0x0002,
            _CreateLogData(data_items=[_CreateDataItem(0x99, b"")]),
        )
        chunks = [
            _CreateCatalogChunk(),
            _CreateChunkSetChunk([_CreateFirehoseChunk([tracepoint])]),
        ]
        with self.assertRaisesRegex(errors.ParseError, "value type: 0x99"):
            self._ReadLogEntries(chunks, debug=True)

        for chunks, error_message in (
            ([_CreateCatalogChunk(process_entries=2)], "proc_id: 1@2 already set"),
            ([_CreateChunk(0x1234, b"")], "chunk tag: 0x1234"),
            (
                [_CreateChunkSetChunk([], marker=b"bv4x")],
                "end of LZ4 block marker",
            ),
            (
                [_CreateChunk(0x600D, struct.pack("<4sII", b"bv4x", 0, 0))],
                "start of LZ4 block marker",
            ),
        ):
            with self.assertRaisesRegex(errors.ParseError, error_message):
                self._ReadLogEntries(chunks)

    def testReadHeaderChunkWithUnsupportedFlags(self):
        """Tests the _ReadHeaderChunk function with unsupported flags."""
        test_file = unified_logging.TraceV3File()
        file_object = io.BytesIO(_CreateHeaderChunk(flags=2))

        with self.assertRaisesRegex(errors.ParseError, "flags: 0x0002"):
            test_file._ReadHeaderChunk(file_object, 16)

    def testMissingFilePaths(self):
        """Tests the file open functions without paths."""
        test_file = unified_logging.TraceV3File()

        self.assertIsNone(test_file._OpenDSCFile("00"))
        self.assertIsNone(test_file._OpenTimesyncDatabaseFile("1.timesync"))
        self.assertIsNone(test_file._OpenUUIDTextFile("0000"))

        with tempfile.TemporaryDirectory() as temp_directory:
            test_file = unified_logging.TraceV3File(
                file_system_helper=test_lib.TestFileSystemHelper()
            )
            test_file._timesync_path = temp_directory
            test_file._uuidtext_path = temp_directory

            self.assertIsNone(test_file._OpenDSCFile("00"))
            self.assertIsNone(test_file._OpenTimesyncDatabaseFile("1.timesync"))
            self.assertIsNone(test_file._OpenUUIDTextFile("0000"))

    def testReadLogEntriesWithoutCatalog(self):
        """Tests the ReadLogEntries function without a catalog chunk."""
        tracepoint = _CreateTracepoint(
            0x04, 0, 0x000A, _CreateLogData(fields=_LIBRARY_UUID.bytes)
        )
        chunks = [_CreateChunkSetChunk([_CreateFirehoseChunk([tracepoint])])]

        log_entries, _ = self._ReadLogEntries(chunks)

        self.assertEqual(len(log_entries), 4)
        self.assertEqual(log_entries[3].event_message, "plain")
        self.assertEqual(log_entries[3].process_identifier, 0)
        self.assertIsNone(log_entries[3].process_image_path)

    def testReadLogEntriesWithMissingOversizeData(self):
        """Tests dynamic strings with a missing oversize data reference."""
        tracepoints = [
            _CreateTracepoint(
                0x04,
                0,
                0x0002 | 0x0800,
                struct.pack("<IBBB", 0x100, 9, 0, 0),
                string_reference=0x80000000 | _PLAIN_OFFSET,
            ),
            _CreateTracepoint(
                0x06,
                0x81,
                0x0002 | 0x8000,
                struct.pack("<IQIBB", 0x100, 1, 0x80000000 | _NAME_OFFSET, 0, 0),
            ),
        ]
        chunks = [
            _CreateCatalogChunk(),
            _CreateChunkSetChunk([_CreateFirehoseChunk(tracepoints)]),
        ]

        log_entries, _ = self._ReadLogEntries(chunks)

        self.assertEqual(log_entries[3].format_string, "%s")
        self.assertEqual(log_entries[3].event_message, "<decode: missing data>")
        self.assertEqual(log_entries[4].signpost_name, "%s")

    def testReadLogEntriesWithUnalignedHeaderChunk(self):
        """Tests a header chunk of which the size is not a multiple of 8."""
        header_chunk = _CreateHeaderChunk()
        header_chunk = _CreateChunk(0x1000, header_chunk[16:] + bytes(4))
        tracepoint = _CreateTracepoint(0x04, 0, 0x0002, _CreateLogData())
        chunks = [
            _CreateCatalogChunk(),
            _CreateChunkSetChunk([_CreateFirehoseChunk([tracepoint])]),
        ]

        log_entries, _ = self._ReadLogEntries(chunks, header_chunk=header_chunk)

        self.assertEqual(log_entries[3].event_message, "plain")

    def testReadLogEntriesWithTrailingFirehoseData(self):
        """Tests debug output of trailing firehose chunk data."""
        tracepoint = _CreateTracepoint(0x04, 0, 0x0002, _CreateLogData())
        firehose_chunk = _CreateFirehoseChunk([tracepoint])
        # The chunk data is larger than the public data size.
        firehose_chunk = _CreateChunk(0x6001, firehose_chunk[16:] + b"trailing")
        chunks = [_CreateCatalogChunk(), _CreateChunkSetChunk([firehose_chunk])]

        _, output = self._ReadLogEntries(chunks, debug=True)

        self.assertIn("Trailing firehose chunk data", output)

    def testGetDSCFileWithSmallCache(self):
        """Tests the _GetDSCFile function when a cached file is removed."""

        class TestTraceV3File(unified_logging.TraceV3File):
            """Tracev3 file with a small cache."""

            _MAXIMUM_CACHED_FILES = 1

        test_file = TestTraceV3File(file_system_helper=test_lib.TestFileSystemHelper())

        with tempfile.TemporaryDirectory() as temp_directory:
            for name in ("01", "02"):
                _WriteFile(os.path.join(temp_directory, "dsc", name), _CreateDSCFile())

            test_file._uuidtext_path = temp_directory
            first_dsc_file = test_file._GetDSCFile("01")
            second_dsc_file = test_file._GetDSCFile("02")

            self.assertEqual(list(test_file._cached_dsc_files), ["02"])
            with self.assertRaisesRegex(OSError, "not opened"):
                first_dsc_file.Close()

            second_dsc_file.Close()


class TraceV3FileFormatTest(test_lib.BaseTestCase):
    """Tests for the tracev3 file formatting and helper functions."""

    # pylint: disable=protected-access

    def testFormatArrays(self):
        """Tests the array formatting functions."""
        test_file = unified_logging.TraceV3File()

        self.assertEqual(
            test_file._FormatArrayOfStrings(["a", "b"]), "\t[000] a\n\t[001] b\n"
        )
        entry = test_file._GetDataTypeMap(
            "tracev3_catalog_sub_system_entry"
        ).CreateStructureValues(identifier=1, sub_system_offset=2, category_offset=3)
        self.assertEqual(
            test_file._FormatArrayOfCatalogSubSystemEntries([entry]),
            "\tidentifier: 1, sub_system_offset: 2, category_offset: 3\n",
        )
        entry = test_file._GetDataTypeMap(
            "tracev3_catalog_uuid_entry"
        ).CreateStructureValues(
            load_address_upper=1,
            load_address_lower=2,
            size=3,
            unknown1=4,
            uuid_index=5,
        )
        self.assertEqual(
            test_file._FormatArrayOfCatalogUUIDEntries([entry]),
            "\tload address: 0x000100000002, size: 3, UUID index: 5, unknown1: 0x4\n",
        )
        self.assertEqual(
            test_file._FormatArrayOfUUIDS([_MAIN_UUID]), f"\t[000] {_MAIN_UUID!s}\n"
        )

    def testFormatValues(self):
        """Tests the value formatting functions."""
        test_file = unified_logging.TraceV3File()

        for function, value, expected_string in (
            (test_file._FormatChunkTag, 0x6001, "0x00006001 (Firehose)"),
            (test_file._FormatChunkTag, 1, "0x00000001"),
            (test_file._FormatFirehoseStreamType, 0, "0x00 (persist)"),
            (test_file._FormatFirehoseStreamType, 3, "0x03"),
            (test_file._FormatFirehoseTracepointLogType, 0x10, "0x10 (Error)"),
            (test_file._FormatFirehoseTracepointLogType, 5, "0x05"),
            (test_file._FormatFirehoseTracepointRecordType, 4, "0x04 (Log)"),
            (test_file._FormatFirehoseTracepointRecordType, 5, "0x05"),
        ):
            self.assertEqual(function(value), expected_string)

        data_range = test_file._GetDataTypeMap(
            "tracev3_firehose_tracepoint_data_range"
        ).CreateStructureValues(offset=16, size=8)
        self.assertEqual(
            test_file._FormatDataRange(data_range), "offset: 0x0010, size: 8"
        )
        self.assertEqual(
            test_file._FormatHeaderFlags(3),
            ("0x0003\n\t(64bits)\n\t(is_boot)\n\n", False),
        )

    def testFormatFirehoseTracepointFlags(self):
        """Tests the _FormatFirehoseTracepointFlags function."""
        test_file = unified_logging.TraceV3File()

        formatted_flags, _ = test_file._FormatFirehoseTracepointFlags(0x9F31)
        for flag in (
            0x0001,
            0x0010,
            0x0020,
            0x0100,
            0x0200,
            0x0400,
            0x0800,
            0x1000,
            0x8000,
        ):
            self.assertIn(f"(0x{flag:04x})", formatted_flags)

        for strings_file_type, expected_string in (
            (0x0002, "uuidtext file by proc_id"),
            (0x0004, "DSC file (0x0004)"),
            (0x0008, "uuidtext file by reference"),
            (0x000A, "uuidtext file by identifier"),
            (0x000C, "DSC file (0x000c)"),
        ):
            formatted_flags, _ = test_file._FormatFirehoseTracepointFlags(
                strings_file_type
            )
            self.assertIn(expected_string, formatted_flags)

    def testGetImageValuesWithoutStringsFileIdentifier(self):
        """Tests the _GetImageValues function without a strings file identifier."""
        test_file = unified_logging.TraceV3File()

        firehose_tracepoint = test_file._GetDataTypeMap(
            "tracev3_firehose_tracepoint"
        ).CreateStructureValues(flags=0x000A)
        tracepoint_data_object = test_file._GetDataTypeMap(
            "tracev3_firehose_tracepoint_log"
        ).CreateStructureValues(uuidtext_file_identifier=None)

        with self.assertRaisesRegex(errors.ParseError, "strings file identifier"):
            test_file._GetImageValues(
                None, firehose_tracepoint, tracepoint_data_object, 0, False
            )

    def testDecodeValue(self):
        """Tests the _DecodeValue function."""
        test_file = unified_logging.TraceV3File()
        string_formatter = unified_logging.StringFormatter()
        string_formatter.ParseFormatString("%{bogus}d %{public}y")

        self.assertEqual(
            test_file._DecodeValue(None, 0, b""),
            "<decode: missing string formatter>",
        )
        self.assertEqual(
            test_file._DecodeValue(string_formatter, 5, b""),
            "<decode: missing decoder>",
        )
        self.assertEqual(
            test_file._DecodeValue(string_formatter, 0, b""),
            "<decode: unsupported decoder: bogus>",
        )


class UnifiedLoggingFileErrorTest(test_lib.BaseTestCase):
    """Tests for the dsc, timesync and uuidtext files."""

    # pylint: disable=protected-access

    def testDSCFile(self):
        """Tests reading a dsc file and retrieving image values."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.DSCFile(debug=True, output_writer=output_writer)
        test_file._file_object = io.BytesIO(_CreateDSCFile())
        test_file.ReadFileObject(test_file._file_object)

        image_values = test_file.GetImageValues(_PLAIN_OFFSET, False)
        self.assertEqual(image_values.string, "plain")
        self.assertEqual(image_values.path, "/dsc/image")

        image_values = test_file.GetImageValues(0x100001, True)
        self.assertEqual(image_values.string, "%s")

        self.assertIsNone(test_file.GetImageValues(1, False))
        self.assertIsNone(test_file.GetImageValues(0x900000, False))
        self.assertRegex("".join(output_writer.output), "Image path\t+: /dsc/image")

    def testDSCFileWithUnsupportedValues(self):
        """Tests reading a dsc file with unsupported values."""
        test_file = unified_logging.DSCFile()

        for data, error_message in (
            (_CreateDSCFile(signature=b"hcsx"), "file header.*hcsx"),
            (_CreateDSCFile(major_version=3), "format version: 3.0"),
        ):
            with self.assertRaisesRegex(errors.ParseError, error_message):
                test_file._ReadFileHeader(io.BytesIO(data))

        for function in (
            test_file._ReadRangeDescriptors,
            test_file._ReadUUIDDescriptors,
        ):
            with self.assertRaisesRegex(errors.ParseError, "format version: 3"):
                list(function(io.BytesIO(), 0, 3, 1))

    def testTimesyncDatabaseFile(self):
        """Tests reading records of a timesync database file."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.TimesyncDatabaseFile(
            debug=True, output_writer=output_writer
        )
        data = _CreateTimesyncBootRecord() + _CreateTimesyncSyncRecord(1, 2)
        test_file._file_size = len(data)
        test_file._file_object = io.BytesIO(data)

        records = list(test_file.ReadRecords())

        self.assertEqual([record.record_size for record in records], [48, 32])
        self.assertIn("1970-01-01 00:00:00.005000000", "".join(output_writer.output))

        with self.assertRaisesRegex(errors.ParseError, "signature: b'no'"):
            test_file._ReadRecord(io.BytesIO(b"no"), 0)

    def testUUIDTextFile(self):
        """Tests reading an uuidtext file."""
        output_writer = test_lib.TestOutputWriter()
        test_file = unified_logging.UUIDTextFile(
            debug=True, output_writer=output_writer
        )
        test_file._file_object = io.BytesIO(_CreateUUIDTextFile(b"/bin/main"))
        test_file.ReadFileObject(test_file._file_object)

        self.assertEqual(test_file.GetImagePath(), "/bin/main")
        self.assertEqual(test_file.GetString(_PLAIN_OFFSET), "plain")
        self.assertIsNone(test_file.GetString(1))
        self.assertIsNone(test_file.GetString(0x9000))
        self.assertRegex("".join(output_writer.output), "Format string\t+: plain")

        data = _CreateUUIDTextFile(b"/bin/main", major_version=3)
        with self.assertRaisesRegex(errors.ParseError, "format version: 3.1"):
            test_file._ReadFileHeader(io.BytesIO(data))

    def testDSCFileWithUnsupportedSignature(self):
        """Tests the _ReadFileHeader function with an unsupported signature."""

        class TestDSCFile(unified_logging.DSCFile):
            """dsc file with a header definition without a signature value."""

            _FABRIC = dtfabric_fabric.DataTypeFabric(yaml_definition=b"""\
name: byte
type: integer
attributes:
  size: 1
  units: bytes
---
name: dsc_file_header
type: structure
members:
- name: signature
  type: stream
  element_data_type: byte
  number_of_elements: 4
""")

        with self.assertRaisesRegex(errors.ParseError, "Unsupported signature"):
            TestDSCFile()._ReadFileHeader(io.BytesIO(b"hcsx"))


class UnifiedLoggingValuesTest(test_lib.BaseTestCase):
    """Tests for the Unified Logging value classes and decoders."""

    # pylint: disable=protected-access

    def testImageValuesGetStringFormatter(self):
        """Tests the GetStringFormatter function of image values."""
        image_values = unified_logging.ImageValues(string="a %d")

        string_formatter = image_values.GetStringFormatter()

        self.assertIs(image_values.GetStringFormatter(), string_formatter)
        self.assertEqual(string_formatter.FormatString(["1"]), "a 1")

    def testStringFormatterWithMissingValues(self):
        """Tests the StringFormatter functions with missing values."""
        string_formatter = unified_logging.StringFormatter()
        string_formatter.ParseFormatString("a %d")

        self.assertEqual(string_formatter.FormatString([]), "a <decode: missing data>")
        self.assertEqual(string_formatter.GetDecoderNamesByIndex(1), [])
        self.assertIsNone(string_formatter.GetFormatStringOperator(1))

    def testLogEntryLessThan(self):
        """Tests the comparison of log entries."""
        first_entry = unified_logging.LogEntry()
        first_entry.timestamp = 1
        second_entry = unified_logging.LogEntry()
        second_entry.timestamp = 2

        self.assertLess(first_entry, second_entry)
        self.assertFalse(second_entry < first_entry)

    def testDecodersWithUnsupportedSize(self):
        """Tests the decoders with a value of an unsupported size."""
        for decoder_name in (
            "errno",
            "internal:m",
            "internal:f",
            "in_addr",
            "in6_addr",
            "location:_CLClientManagerStateTrackerState",
            "location:_CLLocationManagerStateTrackerState",
            "location:SqliteResult",
            "mdns:dns.counts",
            "mdns:dnshdr",
            "mdns:dns.idflags",
            "mdns:protocol",
            "mdns:nreason",
            "mdns:rrtype",
            "odtypes:ODError",
            "odtypes:mbridtype",
            "odtypes:nt_sid_t",
            "internal:i",
            "internal:u",
            "sockaddr",
            "signpost.description:begin_time",
        ):
            decoder = unified_logging.TraceV3File._FORMAT_STRING_DECODERS[decoder_name]
            self.assertEqual(
                decoder.FormatValue(b"abc"),
                "<decode: unsupported value>",
                decoder_name,
            )

    def testDecodersWithUndecodableString(self):
        """Tests the string decoders with data that is not UTF-8."""
        for decoder_name in (
            "internal:s",
            "location:escape_only",
            "signpost.telemetry:string1",
        ):
            decoder = unified_logging.TraceV3File._FORMAT_STRING_DECODERS[decoder_name]
            self.assertEqual(
                decoder.FormatValue(b"\xff"),
                "<decode: unsupported value>",
                decoder_name,
            )

    def testDecoderVariants(self):
        """Tests other variants of the decoders."""
        decoder = unified_logging.OpenDirectoryMembershipDetailsFormatStringDecoder()
        self.assertEqual(decoder.FormatValue(b""), "<decode: unsupported value>")
        self.assertEqual(decoder.FormatValue(b"\x99"), "ERROR: unsupported type: 0x99")

        decoder = unified_logging.FileModeFormatStringDecoder()
        self.assertEqual(decoder.FormatValue(b"\xff\x81\x00\x00"), "-rwxrwxrwx")

        for decoder_class, value, expected_string in (
            (unified_logging.FloatingPointFormatStringDecoder, 1.5, "1.500000"),
            (unified_logging.SignedIntegerFormatStringDecoder, -2, "-2"),
            (unified_logging.UnsignedIntegerFormatStringDecoder, 3, "3"),
        ):
            data = struct.pack("<d" if isinstance(value, float) else "<i", value)
            self.assertEqual(decoder_class().FormatValue(data), expected_string)

        decoder = unified_logging.StringFormatStringDecoder()
        self.assertEqual(decoder.FormatValue(b"text\x00"), "text")

    def testSignpostStringValues(self):
        """Tests the _GetStringValue function of the signpost decoders."""
        for decoder in (
            unified_logging.SignpostDescriptionAttributeFormatStringDecoder(),
            unified_logging.SignpostTelemetryNumberFormatStringDecoder(),
        ):
            for specifier, value, expected_string in (
                ("d", b"", ""),
                ("f", struct.pack("<f", 1.5), "1.5"),
                ("f", struct.pack("<d", 2.5), "2.5"),
                ("f", b"abc", "<decode: unsupported value>"),
                ("u", b"\xff", "255"),
                ("u", b"abc", "<decode: unsupported value>"),
                ("d", b"\xff", "-1"),
                ("d", b"abc", "<decode: unsupported value>"),
                ("s", b"text\x00", "text"),
                ("s", b"\xff", "<decode: unsupported value>"),
                ("y", b"a", "<decode: unsupported value>"),
            ):
                format_string_operator = unified_logging.FormatStringOperator(
                    specifier=specifier
                )
                self.assertEqual(
                    decoder._GetStringValue(
                        value, format_string_operator=format_string_operator
                    ),
                    expected_string,
                    (specifier, value),
                )

            self.assertEqual(decoder._GetStringValue(b"text"), "text")


if __name__ == "__main__":
    unittest.main()
