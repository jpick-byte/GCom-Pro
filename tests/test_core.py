"""Check decisions against the fictional casebook and failure scenarios."""
import unittest
from dataclasses import replace
from examples.support.audit import audit, CUTOFF, instant, sample
from examples.clarity.evaluate import evaluate, HANDOFF, PLAN
from examples.orchestration.workflow import Desk, Job, Phase


class TicketAuditTests(unittest.TestCase):
    def setUp(self):
        self.rows = sample()
        self.end = instant(CUTOFF)

    def queue(self, when):
        return {entry.ticket: entry for entry in audit(self.rows, instant(when))[1]}

    def test_morning_queue_matches_reference(self):
        count, queue = audit(self.rows, self.end)
        self.assertEqual((len(self.rows), count, count - len(queue)), (64, 24, 19))
        self.assertEqual([(r.ticket, r.priority, r.owner, r.deadline.hour) for r in queue], [
            ("4187", "Urgent", "Billing Lead", 9),
            ("4190", "Urgent", "Identity Specialist", 9),
            ("4195", "Review", "Billing Specialist", 11),
            ("4201", "Review", "Data Specialist", 11),
            ("4206", "Review", "Provisioning Lead", 11),
        ])

    def test_out_of_order_events(self):
        self.assertEqual(audit(reversed(self.rows), self.end), audit(self.rows, self.end))

    def test_internal_note_is_not_a_reply(self):
        self.assertEqual(self.queue(CUTOFF)["4190"].reasons,
                         ("Missed promise", "Repeat follow-ups"))

    def test_later_public_reply_clears_signal(self):
        self.assertIn("4196", self.queue("2026-11-16T12:40:00-05:00"))
        self.assertNotIn("4196", self.queue("2026-11-16T12:47:00-05:00"))

    def test_promise_must_be_past_due(self):
        self.assertNotIn("4195", self.queue("2026-11-16T16:00:00-05:00"))
        self.assertIn("4195", self.queue("2026-11-16T16:00:01-05:00"))

    def test_waiting_for_the_customer(self):
        waiting = [dict(row, next_reply_from="Customer") for row in self.rows]
        self.assertEqual(audit(waiting, self.end), (24, []))

    def test_offsets_and_review_day(self):
        record = self.queue("2026-11-17T04:00:00+00:00")["4187"]
        self.assertEqual(record.deadline.isoformat(), "2026-11-17T09:00:00-05:00")

    def test_reject_naive_timestamp(self):
        with self.assertRaises(ValueError):
            instant("2026-11-16T23:00:00")


class EvaluationTests(unittest.TestCase):
    def test_missing_evidence_calls_for_measurement(self):
        self.assertEqual(evaluate(HANDOFF, PLAN), [])
        bad = replace(PLAN, total_minutes=0, next_measurement=" ")
        self.assertEqual(evaluate(HANDOFF, bad), ["Unsupported figure", "No measurement plan"])

    def test_measured_zero_is_different_from_missing_evidence(self):
        case = replace(HANDOFF, minutes=(0, 0))
        self.assertEqual(evaluate(case, replace(PLAN, total_minutes=0)), [])
        self.assertEqual(evaluate(case, PLAN), ["Total does not match the records"])

    def test_recompute_total(self):
        case = replace(HANDOFF, minutes=(30, 45, 15))
        self.assertEqual(evaluate(case, replace(PLAN, total_minutes=90)), [])
        self.assertEqual(evaluate(case, replace(PLAN, total_minutes=91)),
                         ["Total does not match the records"])

    def test_wrong_scope_and_owner(self):
        bad = replace(PLAN, review="Budget review", verifier="", requires_approval=False)
        self.assertEqual(evaluate(HANDOFF, bad),
                         ["Wrong review", "Wrong or missing verifier", "Missing approval"])


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.job, self.desk = Job("case-1", "Check the ledger"), Desk()

    def test_no_implicit_approval(self):
        with self.assertRaises(RuntimeError):
            self.job.attempt(self.desk)
        with self.assertRaises(PermissionError):
            self.job.review("Assistant", True)
        with self.assertRaises(ValueError):
            self.job.review("Support lead", "yes")
        self.assertFalse(self.desk.receipts)

    def test_declined_drafts_stop(self):
        self.job.review("Support lead", False)
        with self.assertRaises(RuntimeError):
            self.job.attempt(self.desk)
        self.assertFalse(self.desk.receipts)

    def test_edit_invalidates_approval(self):
        self.job.review("Support lead", True)
        self.job.draft = "Issue the credit"
        with self.assertRaises(ValueError):
            self.job.attempt(self.desk)
        self.assertFalse(self.desk.receipts)

    def test_acknowledgement_lost(self):
        self.job.review("Support lead", True)
        self.job.attempt(self.desk, lose_reply=True)
        self.assertEqual(self.job.phase, Phase.RETRY)
        self.job.attempt(self.desk)
        self.assertEqual((self.job.phase, self.job.receipt, len(self.desk.receipts)),
                         (Phase.DONE, "R-001", 1))
        with self.assertRaises(RuntimeError):
            self.job.attempt(self.desk)

    def test_repeated_timeout_requires_reconciliation(self):
        self.job.review("Support lead", True)
        for _ in range(3):
            self.job.attempt(self.desk, lose_reply=True)
        self.assertEqual(self.job.phase, Phase.ESCALATED)
        self.assertEqual(len(self.desk.receipts), 1)
        with self.assertRaises(RuntimeError):
            self.job.attempt(self.desk)

    def test_conflicting_request_ids(self):
        self.desk.accept("case-1", "Check the ledger")
        with self.assertRaises(ValueError):
            self.desk.accept("case-1", "Different action")
