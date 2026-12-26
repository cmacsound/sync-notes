import unittest

from syncnotes.timecode import format_timecode, parse_timecode


class TestParseTimecode(unittest.TestCase):
    def test_bare_seconds(self):
        self.assertEqual(parse_timecode("12.5"), 12.5)

    def test_numeric_passthrough(self):
        self.assertEqual(parse_timecode(90), 90.0)

    def test_mm_ss(self):
        self.assertEqual(parse_timecode("02:03"), 123.0)

    def test_hms_with_millis(self):
        self.assertAlmostEqual(parse_timecode("01:02:03.500"), 3723.5, places=6)

    def test_smpte_frames(self):
        # 01:02:03:12 at 24 fps = 3723 + 12/24 = 3723.5
        self.assertAlmostEqual(parse_timecode("01:02:03:12", 24), 3723.5, places=6)

    def test_semicolon_frames(self):
        self.assertAlmostEqual(parse_timecode("01:02:03;12", 24), 3723.5, places=6)

    def test_frame_exceeds_rate_raises(self):
        with self.assertRaises(ValueError):
            parse_timecode("00:00:00:30", 24)

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            parse_timecode("   ")


class TestFormatTimecode(unittest.TestCase):
    def test_clock_style(self):
        self.assertEqual(format_timecode(3723.5, style="clock"), "01:02:03.500")

    def test_smpte_style(self):
        self.assertEqual(format_timecode(3723.5, 24, style="smpte"), "01:02:03:12")

    def test_zero(self):
        self.assertEqual(format_timecode(0, style="clock"), "00:00:00.000")

    def test_unknown_style_raises(self):
        with self.assertRaises(ValueError):
            format_timecode(1.0, style="nope")


if __name__ == "__main__":
    unittest.main()