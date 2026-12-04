from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path
from random import Random
from unittest import TestCase

from screen import screen,scenarios


def rows(times,rates):
    return [dict(time=t,rate=r) for t,r in zip(times,rates)]


class TestScreen(TestCase):
    def test_archived_comparison(self):
        s=json.loads(Path(__file__).with_name("stemm.json").read_text(),parse_float=Q)
        a=scenarios(s)
        self.assertEqual(a["date_only_nominal"]["minimum_compatible_cap"],Q(403,10))
        self.assertEqual(a["date_only_sensitivity"]["minimum_compatible_cap"],Q(359,10))
        self.assertEqual(a["dive_log_nominal"]["minimum_compatible_cap"],Q(7254,127))
        self.assertEqual(a["dive_log_sensitivity"]["minimum_compatible_cap"],Q(6462,127))

    def test_up_and_back_requires_a_chain(self):
        r=screen(rows([(0,0),(0,10),(10,10)],[(0,0),(10,10),(0,0)]))
        self.assertEqual(r["minimum_compatible_cap"],2)
        self.assertEqual(r["certificate"]["path"],["0","1","2"])
        self.assertEqual([p["time"] for p in r["witness"]],[0,5,10])

    def test_unbounded_requirement(self):
        r=screen(rows([(1,1),(1,1)],[(0,0),(1,1)]))
        self.assertEqual(r["status"],"no_finite_cap")

    def test_order_conflict(self):
        r=screen(rows([(3,4),(1,2)],[(0,0),(0,0)]))
        self.assertEqual(r["status"],"inconsistent_order")

    def test_zero_cap(self):
        r=screen(rows([(0,1),(0,1),(2,2)],[(2,4),(1,3),(3,5)]))
        self.assertEqual(r["minimum_compatible_cap"],0)
        self.assertEqual([w["rate"] for w in r["witness"]],[3,3,3])

    def test_against_joint_time_and_rate_enumeration(self):
        rnd=Random(203)
        for _ in range(100):
            ts=[sorted([rnd.randrange(6),rnd.randrange(6)]) for i in range(3)]
            ys=[sorted([rnd.randrange(6),rnd.randrange(6)]) for i in range(3)]
            # At unit cap all forced time-separation lengths are integers;
            # earliest feasible times and corresponding envelope rates are integers.
            oracle=any(t[0]<=t[1]<=t[2] and
                       abs(y[0]-y[1])<=t[1]-t[0] and abs(y[1]-y[2])<=t[2]-t[1]
                       for t in product(*(range(a,b+1) for a,b in ts))
                       for y in product(*(range(a,b+1) for a,b in ys)))
            r=screen(rows(ts,ys))
            self.assertEqual(r["status"]=="bounded_below" and r["minimum_compatible_cap"]<=1,oracle)
            if r["status"]=="bounded_below":
                w=r["witness"]
                K=r["minimum_compatible_cap"]
                for z,(a,b),(l,u) in zip(w,ts,ys):
                    self.assertTrue(a<=z["time"]<=b)
                    self.assertTrue(l<=z["rate"]<=u)
                for x,y in zip(w,w[1:]):
                    self.assertLessEqual(abs(x["rate"]-y["rate"]),K*(y["time"]-x["time"]))
