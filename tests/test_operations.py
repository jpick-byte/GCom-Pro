"""Two-sided checks for the five supporting examples."""
import unittest
from datetime import datetime, timezone
from graphlib import CycleError

from examples.brand_studio import Brief, Design, OPTIONS, revise
from examples.lead_routing import Inquiry, route
from examples.onboarding import ready
from examples.scheduling import ET, propose
from examples.website_qa import CHECKS, DEVICES, blockers


class SchedulingTests(unittest.TestCase):
    def setUp(self):
        self.start = datetime(2026, 11, 17, 9, tzinfo=ET)
        self.window = self.start, self.start.replace(hour=12)

    def test_busy_interval_across_time_zones(self):
        occupied = [(datetime(2026, 11, 17, 14, tzinfo=timezone.utc),
                     datetime(2026, 11, 17, 15, tzinfo=timezone.utc))]
        self.assertEqual(propose(self.window, occupied), self.start.replace(hour=10, minute=10))

    def test_buffer_allows_exact_fit(self):
        busy = [(self.start.replace(minute=40), self.window[1])]
        self.assertEqual(propose(self.window, busy), self.start)
        self.assertIsNone(propose(self.window, busy, minutes=31))

    def test_invalid_duration(self):
        with self.assertRaises(ValueError):
            propose(self.window, [], minutes=0)


class IntakeTests(unittest.TestCase):
    def test_duplicate_inquiry_keeps_owner(self):
        entry = Inquiry("e", "a", "training", True)
        rows = list(route([entry, entry], {"a": "Success"}))
        self.assertEqual(rows, [("e", "Success", "Consult Enablement through the account owner")])

    def test_no_permission_or_unknown_request(self):
        rows = list(route([Inquiry("1", "a", "training", False),
                           Inquiry("2", "b", "other", True)], {}))
        self.assertEqual(rows, [("1", "Intake", "Hold outreach"), ("2", "Intake", "Clarify service")])

    def test_conflicting_duplicates(self):
        with self.assertRaises(ValueError):
            list(route([Inquiry("1", "a", "training", True),
                        Inquiry("1", "b", "training", True)], {}))


class WebsiteTests(unittest.TestCase):
    def setUp(self):
        self.receipts = {(d, c): True for d in DEVICES for c in CHECKS}
        self.pages = {"/": '<a href="/book#form">Book</a>', "/book": '<form id="form"></form>'}

    def test_anchors_and_pages(self):
        self.assertFalse(list(blockers(self.pages, self.receipts)))
        self.pages["/book"] = "<form></form>"
        self.assertEqual(list(blockers(self.pages, self.receipts)), ["/ → /book#form | Missing section"])
        del self.pages["/book"]
        self.assertEqual(list(blockers(self.pages, self.receipts)), ["/ → /book#form | Missing page"])

    def test_missing_evidence_holds_release(self):
        del self.receipts["tablet", "confirmation"]
        self.assertEqual(list(blockers(self.pages, self.receipts)), ["tablet | Verify confirmation"])


class LaunchTests(unittest.TestCase):
    def test_parallel_preparation(self):
        self.assertEqual(set(ready(["Signed scope"])),
                         {("Account access", "Administrator"), ("Training plan", "Enablement lead")})

    def test_incomplete_prerequisite(self):
        with self.assertRaises(ValueError):
            list(ready(["First workflow"]))

    def test_circular_plan(self):
        with self.assertRaises(CycleError):
            list(ready([], {"A": ("Lead", ("B",)), "B": ("Lead", ("A",))}))


class DesignTests(unittest.TestCase):
    def setUp(self):
        self.design = Design(Brief("Homeowners", "Schedule a visit"))

    def test_all_photos_preserve_the_brief(self):
        for photo in OPTIONS["photo"]:
            edited = revise(self.design, 0, photo=photo)
            self.assertEqual(edited.brief, self.design.brief)
            self.assertIs(revise(edited, 1, photo=photo), edited)

    def test_old_draft_cannot_overwrite_new_choices(self):
        selected = revise(self.design, 0, palette="Orchid")
        with self.assertRaises(ValueError):
            revise(selected, 0, palette="Lagoon")

    def test_discovery_is_separate(self):
        with self.assertRaises(ValueError):
            revise(self.design, 0, brief="New scope")
