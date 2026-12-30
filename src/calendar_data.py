"""Read GitHub's public contribution grid, with an optional GraphQL fallback."""

import json
import re
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen


_MONTHS = "January February March April May June July August September October November December".split()
_LABEL = re.compile(
    r"(No|\d+|\d{1,3}(?:,\d{3})+) contributions? on ([A-Za-z]+) "
    r"(\d{1,2})(?:st|nd|rd|th)?(?:, (\d{4}))?\.?"
)
_QUERY = """
query ProfileCalendar($login: String!) {
  user(login: $login) {
    login
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def _year(days: dict[date, int]) -> dict[date, int]:
    # GitHub pads the left side to the beginning of a week.
    ordered = sorted(days)
    if not ordered:
        raise ValueError('Empty calendar')
    end = ordered[-1]
    try:
        previous = end.replace(year=end.year-1)
    except ValueError:  # February 29
        previous = date(end.year-1, 2, 28)
    span = (end - previous).days
    if len(ordered) < span or (ordered[-1] - ordered[0]).days + 1 != len(ordered):
        raise ValueError("Missing or incomplete GitHub contribution calendar")
    return {d: days[d] for d in ordered[-span:]}


class _Calendar(HTMLParser):
    """Dates are in weekday order. Match counts by tooltip target, never by position."""

    def __init__(self):
        super().__init__()
        self.cells = {}
        self.labels = {}
        self.target = None
        self.bounds = None
        self.owner = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "js-calendar-graph" in (a.get("class") or "").split():
            if self.bounds is not None:
                raise ValueError("Multiple contribution calendars")
            self.bounds = a.get("data-from"), a.get("data-to")
            self.owner = a.get("data-url")
        elif tag == "td" and "data-date" in a:
            cell = a.get("id")
            level = a.get("data-level")
            if not cell or not a["data-date"] or level not in {"0", "1", "2", "3", "4"}:
                raise ValueError("Malformed calendar cell")
            value = (date.fromisoformat(a["data-date"]), level)
            if self.cells.setdefault(cell, value) != value:
                raise ValueError("Conflicting calendar cells")
        elif tag == "tool-tip":
            if self.target is not None:
                raise ValueError("Nested contribution labels")
            self.target = a.get("for")
            self.parts = []

    def handle_data(self, data):
        if self.target is not None:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == "tool-tip" and self.target is not None:
            label = " ".join("".join(self.parts).split())
            if self.labels.setdefault(self.target, label) != label:
                raise ValueError("Conflicting contribution labels")
            self.target = None

    def counts(self, username):
        if self.owner and self.owner.lower() != "/" + username.lower():
            raise ValueError("Calendar belongs to another account")
        days = {}
        for cell, (d, level) in self.cells.items():
            match = _LABEL.fullmatch(self.labels.get(cell, ""))
            if not match:
                raise ValueError(f"Missing or invalid contribution count for {d}")
            number, month, day, year = match.groups()
            count = 0 if number == "No" else int(number.replace(",", ""))
            if month != _MONTHS[d.month - 1] or int(day) != d.day or (year and int(year) != d.year):
                raise ValueError(f"Contribution label date mismatch for {d}")
            if (level == "0") != (count == 0) or days.setdefault(d, count) != count:
                raise ValueError(f"Conflicting contribution counts for {d}")
        if self.bounds and days:
            for label, d in zip(self.bounds, (min(days), max(days))):
                if label and label[:10] != d.isoformat():
                    raise ValueError("Calendar dates disagree with the reported range")
        return _year(days)


def load_calendar(username: str, source: Path | None = None) -> dict[date, int]:
    """Return a rolling year of daily counts, oldest first, ending on the last reported day."""
    if not re.fullmatch(r"[a-zA-Z0-9-]{1,39}", username):
        raise ValueError("Invalid GitHub username")
    if source is None:
        request = Request(
            f"https://github.com/users/{username}/contributions",
            headers={"Accept-Language": "en-US", "User-Agent": "profile-calendar/1.0"},
        )
        with urlopen(request, timeout=30) as response:
            html = response.read().decode("utf-8")
    else:
        html = Path(source).read_text(encoding="utf-8")
    parser = _Calendar()
    parser.feed(html)
    parser.close()
    return parser.counts(username)


def load_graphql(username: str, token: str) -> dict[date, int]:
    """Fetch the same rolling year window using a caller-supplied GitHub token."""
    if not re.fullmatch(r"[a-zA-Z0-9-]{1,39}", username):
        raise ValueError("Invalid GitHub username")
    if not token or any(c.isspace() for c in token):
        raise ValueError("Expected a GitHub token")
    request = Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": _QUERY, "variables": {"login": username}}).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "profile-calendar/1.0"},
    )
    request.add_unredirected_header("Authorization", f"Bearer {token}")
    with urlopen(request, timeout=30) as response:
        result = json.load(response)
    if not isinstance(result, dict) or result.get("errors"):
        raise ValueError("GitHub GraphQL request failed")
    days = {}
    try:
        user = result["data"]["user"]
        if user["login"].lower() != username.lower():
            raise ValueError("Calendar belongs to another account")
        calendar = user["contributionsCollection"]["contributionCalendar"]
        for week in calendar["weeks"]:
            for entry in week["contributionDays"]:
                d = date.fromisoformat(entry["date"])
                count = entry["contributionCount"]
                if type(count) is not int or count < 0 or days.setdefault(d, count) != count:
                    raise ValueError(f"Invalid or conflicting contribution count for {d}")
    except (KeyError, TypeError, AttributeError) as error:
        raise ValueError("Malformed GitHub GraphQL calendar") from error
    return _year(days)


def summarize(days: dict[date, int]) -> tuple[int, int, int]:
    """Return total, current streak (today may still be empty), and longest streak."""
    counts = list(_year(days).values())
    current = best = 0
    for count in counts[:-1] if counts[-1] == 0 else counts:
        current = current + 1 if count else 0
        best = max(best, current)
    return sum(counts), current, best
