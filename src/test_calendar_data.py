"""Offline tests for the public calendar and streak rules."""

import json
import unittest
from datetime import date, timedelta
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from calendar_data import load_calendar, load_graphql, summarize


START = date(2023, 12, 31)
MONTHS = "January February March April May June July August September October November December".split()


def cell(i, n=0):
    day = START + timedelta(days=i)
    count = f"{n:,}" if n else "No"
    return (
        f'<td data-date="{day}" id="day-{i}" data-level="{min(n, 4)}"></td>'
        f'<tool-tip for="day-{i}">{count} contribution{"s" if n != 1 else ""} '
        f'on {MONTHS[day.month - 1]} {day.day}.</tool-tip>'
    )


class CalendarTests(unittest.TestCase):
    def parse(self, body):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "calendar.html"
            path.write_text(
                '<div class="js-calendar-graph" data-url="/Example" '
                'data-from="2023-12-31 00:00:00 UTC" data-to="2024-12-31 23:59:59 UTC">'
                + body + "</div>", encoding="utf-8"
            )
            return load_calendar("example", path)

    def test_padding_leap_year_and_duplicates(self):
        counts = {0: 24, 1: 12, 60: 1234, 364: 1, 365: 2}
        body = "".join(cell(i, counts.get(i, 0)) for i in reversed(range(367)))
        days = self.parse(body + cell(364, 1))
        self.assertEqual(len(days), 366)
        self.assertEqual(next(iter(days)), date(2024, 1, 1))
        self.assertEqual(max(days), date(2024, 12, 31))
        self.assertEqual(days[date(2024, 2, 29)], 1234)
        self.assertEqual(summarize(days), (1249, 2, 2))

    def test_bad_data(self):
        body = "".join(cell(i) for i in range(367))
        for bad in (
            "", body.replace(cell(53), ""), body.replace(cell(366), ""),
            body + cell(45, 1), body + cell(45, 1).replace("day-45", "other"),
            body.replace("No contributions", "Unavailable"),
            body.replace("January 1.", "March 1."),
            body.replace('data-level="0"', 'data-level="1"', 1),
            body.replace('for="day-1"', 'for="nonexistent"'),
        ):
            with self.subTest(length=len(bad)), self.assertRaises(ValueError):
                self.parse(bad)

    def test_streak_rules(self):
        days = {START + timedelta(days=i): 0 for i in range(369)}
        self.assertEqual(summarize(days), (0, 0, 0))
        for i in (0, 1, 2, 3, 12, 13, 14, 366, 367):
            days[START + timedelta(days=i)] = 2
        self.assertEqual(summarize(days), (12, 2, 3))
        days[max(days)] = 3
        self.assertEqual(summarize(days), (15, 3, 3))
        self.assertEqual(summarize(dict.fromkeys(days, 1)), (366, 366, 366))


class GraphQLTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"date": (START + timedelta(days=i)).isoformat(), "contributionCount": int(i >= 364)}
            for i in range(367)
        ]

    def payload(self):
        weeks = [{"contributionDays": self.rows[i:i + 7]} for i in range(0, len(self.rows), 7)]
        user = {"login": "Example", "contributionsCollection": {"contributionCalendar": {"weeks": weeks}}}
        return {"data": {"user": user}}

    def fetch(self, payload):
        with patch("calendar_data.urlopen", return_value=BytesIO(json.dumps(payload).encode())) as send:
            result = load_graphql("example", "fake-test-token")
            request = send.call_args.args[0]
            self.assertEqual(request.full_url, "https://api.github.com/graphql")
            self.assertEqual(request.get_method(), "POST")
            self.assertEqual(request.get_header("Authorization"), "Bearer fake-test-token")
            self.assertEqual(json.loads(request.data)["variables"], {"login": "example"})
            self.assertNotIn(b"fake-test-token", request.data)
            return result

    def test_graphql_window(self):
        days = self.fetch(self.payload())
        self.assertEqual(len(days), 366)
        self.assertEqual(min(days), date(2024, 1, 1))
        self.assertEqual(summarize(days), (3, 3, 3))

    def test_graphql_errors(self):
        with patch("calendar_data.urlopen") as send, self.assertRaises(ValueError):
            load_graphql("example", "")
        send.assert_not_called()
        for invalid in (None, {}, {"data": {"user": None}}, dict(self.payload(), errors=[{}])):
            with self.assertRaises(ValueError):
                self.fetch(invalid)
        for bad in (-1, True, 1.5, "1", None):
            self.rows[25]["contributionCount"] = bad
            with self.assertRaises(ValueError):
                self.fetch(self.payload())
        self.rows.pop(25)
        with self.assertRaises(ValueError):
            self.fetch(self.payload())


if __name__ == "__main__":
    unittest.main()
