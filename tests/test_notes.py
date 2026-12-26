import json
import os
import tempfile
import unittest

from syncnotes.notes import load_notes, parse_json_notes, parse_markdown_notes


class TestNoteParsing(unittest.TestCase):
    def test_json_sorted_by_time(self):
        data = [
            {"timecode": "00:01:00", "text": "second"},
            {"timecode": "00:00:30", "text": "first"},
        ]
        path = self._tmp(".json", json.dumps(data))
        try:
            notes = parse_json_notes(path)
        finally:
            os.unlink(path)
        self.assertEqual(len(notes), 2)
        self.assertEqual(notes[0].text, "first")
        self.assertEqual(notes[0].seconds, 30.0)

    def test_json_alt_keys(self):
        data = [{"time": "01:00", "note": "alt keys"}]
        path = self._tmp(".json", json.dumps(data))
        try:
            notes = parse_json_notes(path)
        finally:
            os.unlink(path)
        self.assertEqual(notes[0].seconds, 60.0)
        self.assertEqual(notes[0].text, "alt keys")

    def test_markdown_lines(self):
        content = (
            "# Review notes\n"
            "00:01:23 - tighten this gap\n"
            "- 01:45 - music drop here\n"
            "this line has no timecode and is skipped\n"
        )
        path = self._tmp(".md", content)
        try:
            notes = parse_markdown_notes(path)
        finally:
            os.unlink(path)
        self.assertEqual(len(notes), 2)
        self.assertEqual(notes[0].seconds, 83.0)

    def test_load_notes_dispatches(self):
        data = [{"timecode": "00:00:10", "text": "x"}]
        path = self._tmp(".json", json.dumps(data))
        try:
            notes = load_notes(path)
        finally:
            os.unlink(path)
        self.assertEqual(len(notes), 1)

    def test_unsupported_extension_raises(self):
        path = self._tmp(".xml", "<notes/>")
        try:
            with self.assertRaises(ValueError):
                load_notes(path)
        finally:
            os.unlink(path)

    @staticmethod
    def _tmp(suffix, content):
        fd, path = tempfile.mkstemp(suffix=suffix)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(content)
        return path


if __name__ == "__main__":
    unittest.main()