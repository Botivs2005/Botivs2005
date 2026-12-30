import unittest
from datetime import date, timedelta
from scene import calendar_layer, positions, summarize

class ProfileTests(unittest.TestCase):
    def test_calendar_and_rewards(self):
        for year, length in [(2024, 366), (2026, 365)]:
            days = {date(year, 1, 1) + timedelta(days=i): 0 for i in range(length)}
            for d, n in zip(list(days)[-6:], [1, 2, 3, 4, 7, 8]):
                days[d] = n
            self.assertEqual(summarize(days), (25, 6, 6))
            for mobile in (False, True):
                coords = [(x,y) for _,_,x,y in positions(days, mobile)]
                self.assertEqual(len(set(coords)), length)
                _, active = calendar_layer(days, mobile)
                self.assertEqual(active, [(x,y,k) for (x,y),k in zip(coords[-6:], ['orb','orb1','orb1','orb2','orb2','orb3'])])
