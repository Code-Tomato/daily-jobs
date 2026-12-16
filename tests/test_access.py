import os
import json
import tempfile
from pathlib import Path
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


class StudentRoutes(unittest.TestCase):
    def test_positive_conditions(self):
        for text, terms in [
            ("F-1 students are eligible if they are using Curricular Practical Training (CPT).", ["CPT"]),
            ("Students on an F1 visa with CPT work authorization may be accommodated.", ["CPT"]),
            ("Candidates including eligible F-1 students who obtain appropriate CPT or OPT authorization, may be considered.", ["CPT", "OPT"]),
            ("We welcome applications from all candidates, including international students authorized to work under CPT or OPT.", ["CPT", "OPT", "international students"]),
            ("We can support H1B transfers and OPT.", ["OPT"]),
            ("We're happy to sponsor international candidates (e.g., STEM OPT, OPT, H1B).", ["OPT", "STEM OPT"]),
            ("Must have work authorization (including approved CPT) throughout the role.", ["CPT"]),
        ]:
            with self.subTest(text=text):
                row = flags(text)
                self.assertEqual(row["student_work"], terms)
                self.assertTrue(row["student_condition"])
                self.assertEqual(signals.student_status(row), "conditional")

    def test_separate_terms_and_filters(self):
        row = flags("Applicants should use CPT. We are not considering pre-completion OPT. No visa sponsorship available.")
        self.assertEqual(row["student_excluded"], ["pre-completion OPT"])
        self.assertEqual(row["student_work"], ["CPT"])
        self.assertIn("Applicants should use CPT", publish._md_row(dict(row, company="Company", title="Intern")))
        def match(*args):
            return all(test(row) for _, test in jobs.build_filters(list(args), "."))
        self.assertTrue(match("--cpt", "--international-student", "--student-status", "conditional"))
        self.assertFalse(match("--opt"))
        self.assertFalse(match("--stem-opt"))
        self.assertFalse(match("--sponsors"))
        with self.assertRaises(jobs.Fail):
            jobs.build_filters(["--student-status", "yes"], ".")
        self.assertEqual(signals.student_status(flags("No visa sponsorship available.")), "unknown")
        self.assertEqual(signals.student_status(flags("Not eligible for CPT or OPT.")), "restricted")
        self.assertEqual(signals.student_status(flags("We welcome CPT.")), "accepted")

    def test_alternative_route_after_no_sponsorship(self):
        row = flags("Open to students authorized for the internship period without employer-supported immigration "
                    "sponsorship, or who will be authorized to work through F-1 Curricular Practical Training (CPT) "
                    "approved by their school. We are unable to support F-1 Optional Practical Training (OPT).")
        self.assertEqual(row["student_work"], ["CPT"])
        self.assertEqual(row["student_excluded"], ["OPT"])

    def test_qualification_exception(self):
        text = ("Must be a US Citizen, permanent resident or be an MS student with work authorization "
                "(F1 Visa on CPT accepted only for masters-level students).")
        row = flags(text)
        self.assertFalse(row.get("citizen"))
        self.assertEqual(row["student_work"], ["CPT"])
        self.assertNotIn("student_work", signals.access({"description": text}, {"clearance": True}))
        self.assertNotIn("student_work", flags("We accept CPT. CPT is not accepted."))
        self.assertNotIn("student_work", flags("We are unable to consider those on a temporary visa, such as an OPT visa."))

    def test_history_does_not_imply_eligibility(self):
        import sponsor_history
        companies = {"First Company", "Second Company", "Short", "Third Company"}
        counts = {"FIRST COMPANY, INC.": 5, "SECOND COMPANY LLC": 1, "SECOND COMPANY INC": 2,
                  "SHORT LLC": 2, "THIRD COMPANY PARTNERS": 2}
        data = dict(sponsor_history.matches(companies, counts))
        self.assertEqual(data, {"First Company": ["FIRST COMPANY, INC.", 5]})
        with patch.object(signals, "sponsor_history", return_value=data):
            row = flags("Visa sponsorship is unavailable.", company="First Company")
            self.assertTrue(row["no_sponsor"])
            self.assertEqual(row["h1b_history"]["cases"], 5)
            self.assertNotIn("visa_sponsorship", row)
            self.assertNotIn("student_work", row)
            self.assertTrue(dict(jobs.build_filters(["--sponsor-history"], "."))["sponsor-history"](row))
            history_list = next(pred for name, _, _, pred in publish.LISTS if name == "sponsor-history")
            self.assertFalse(history_list(dict(row, level="intern")))

    def test_published_lists_cut_off_at_snapshot_date(self):
        rows = [dict(company="Employer", title=title, level="intern", family="software", student_work=["CPT"],
                     deadline=deadline, h1b_history={"cases": 2, "period": "FY2026"})
                for title, deadline in [("Expired", "2026-01-01"), ("Last day", "2026-01-02"), ("Unspecified", None)]]
        with tempfile.TemporaryDirectory() as root, patch.object(publish, "read_index", return_value=rows):
            folder = Path(root)
            (folder / "meta.json").write_text(json.dumps(dict(date="2026-01-02", postings=3, companies=1,
                                                             new_today=0, boards={}, families={})))
            (folder / "README.md").write_text("<!-- stats -->\n<!-- /stats -->")
            publish.lists(root, repo=root)
            for name in ("international-students", "sponsor-history", "internships"):
                page = (folder / "jobs" / (name + "-software.md")).read_text()
                self.assertNotIn("Expired", page)
                self.assertIn("Last day", page)
                self.assertIn("Unspecified", page)
