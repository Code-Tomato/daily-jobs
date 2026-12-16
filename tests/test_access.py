import os
import sys
import unittest
from unittest.mock import patch

ROOT = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, os.path.join(ROOT, "skills", "find-jobs", "scripts"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import ats
import jobs
import signals
import publish


def flags(text, **kwargs):
    row = {"title": "Intern", "description": text, **kwargs}
    facts = signals.facts(row)
    return {**facts, **signals.access(row, facts)}


class Access(unittest.TestCase):
    def test_student_without_visa(self):
        r = flags("CPT/OPT is accepted. Visa sponsorship is unavailable.")
        self.assertEqual(r["student_work"], ["CPT", "OPT"])
        self.assertTrue(r["no_sponsor"])
        self.assertNotIn("visa_sponsorship", r)
        self.assertIn("welcomes CPT / OPT", jobs.flags_of(r))
        self.assertTrue(dict(jobs.build_filters(["--international-student"], "."))["international-student"](r))
        self.assertFalse(dict(jobs.build_filters(["--sponsors"], "."))["sponsors"](r))

    def test_student_positive(self):
        for text, expected in [
            ("We accept applicants eligible for CPT and OPT work authorization.", ["CPT", "OPT"]),
            ("We welcome applicants on F-1 OPT and STEM-OPT.", ["OPT", "STEM OPT"]),
            ("International students are encouraged to apply.", ["international students"]),
            ("F-1 students on CPT or OPT are welcome.", ["CPT", "OPT"]),
            ("We accept OPT.", ["OPT"]),
        ]:
            self.assertEqual(flags(text).get("student_work"), expected, text)

    def test_sponsorship_is_independent(self):
        for text in ["We do sponsor visas!", "Visa sponsorship may be available.", "We offer visa sponsorship."]:
            self.assertTrue(flags(text)["visa_sponsorship"])
            self.assertNotIn("student_work", flags(text))

    def test_ambiguous_or_negative(self):
        for text in ["We welcome applicants.", "CPT/OPT not eligible.", "We do not accept OPT.",
                     "We support international students as part of our advising work.",
                     "We accept CPT codes for billing.", "Employees may opt out.",
                     "Unable to sponsor work visas (including CPT, OPT).", "Visa Sponsorship Available: No",
                     "Visa sponsorship available for transfers only.", "We can sponsor visas to Germany.",
                     "Will you require visa sponsorship?", "Is visa sponsorship available?",
                     "No visa sponsorship available.", "We will not sponsor visas."]:
            r = flags(text)
            self.assertNotIn("student_work", r, text)
            self.assertNotIn("visa_sponsorship", r, text)
        self.assertFalse(signals.access({"description": "We accept OPT."}, {"citizen": True}))

    def test_defense(self):
        r = flags("No clearance required.", company="MIT Lincoln Laboratory")
        self.assertTrue(r["defense"])
        self.assertIn("defense-linked", publish._md_row(dict(r, company="Example", title="Intern")))
        self.assertTrue(dict(jobs.build_filters(["--defense"], "."))["defense"](r))
        self.assertFalse(dict(jobs.build_filters(["--no-defense"], "."))["no-defense"](r))
        self.assertFalse(flags("We value veterans.", company="Wildfire Defense Systems").get("defense"))
        self.assertTrue(signals.access({"title": "DoD Program Manager"}, {})["defense"])
        with self.assertRaises(jobs.Fail):
            jobs.build_filters(["--defense", "--no-defense"], ".")

    def test_ashby_spaces(self):
        with patch.object(ats, "get", return_value={"jobs": []}) as get:
            ats.ashby({"slug": "Gray Swan AI"})
            self.assertTrue(get.call_args[0][0].endswith("/Gray%20Swan%20AI"))
