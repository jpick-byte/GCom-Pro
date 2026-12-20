# Zendesk Nightly Ticket Audit

**A customer was promised an update by 3 p.m. The ticket changed hands twice. By the end of the day, nobody owned the reply.**

I implemented Zendesk AI to help a support team summarize and manage tickets. This separate, rule-based example shows how a manager can catch a missed commitment even when the ticket has plenty of internal activity.

[Review the morning queue](./morning-queue.png) · [Inspect the 64 sample events](./events.csv) · [Read the Python code](./audit.py)

## Follow Ticket 4187

![Two customer follow-ups, two internal handoffs, a missed 3 p.m. commitment and no assigned reply owner. The Billing Lead gets a 9 a.m. review.](./ticket-4187.png)

## Decide Which Tickets Belong in the Queue

The audit looks at open and on-hold tickets where the team owes the next reply. It counts a missed promise, two or more follow-ups since the last public agent reply, and an unassigned ticket after a handoff. Each condition counts once. A private note never resets the customer’s wait.

| Signals | Decision | Who acts |
| --- | --- | --- |
| Two or more | Urgent by 9 a.m. ET the following day | Assigned specialist or current team lead |
| One | Review by 11 a.m. ET the following day | Assigned specialist or current team lead |
| None | Keep off the exception list | Standard queue |

**Try ticket 4196.** The customer followed up twice about a receipt. At 12:47 p.m. the agent sent a working copy and asked for confirmation. Should the ticket appear the next morning?

<details>
<summary>See the decision</summary>

No. It qualified at 12:40 p.m. The public reply seven minutes later cleared the follow-ups and moved the next action to the customer. Compare the two runs below to see it leave the queue.

</details>

## Replay the Audit

From the repository root, run these commands with Python 3.9 or later and Eastern time zone data.

```bash
python3 examples/support/audit.py --cutoff 2026-11-16T12:40:00-05:00
python3 -m examples support
```

At 11 p.m. ET the audit checks **24 fictional tickets**. Two are urgent, three need review and 19 stay off the list. The manager verifies the facts before anyone contacts a customer.

![Sample queue with five tickets. The two urgent cases concern an account credit and a sign-in link.](./morning-queue.png)

The CSV supplies a structured promise timestamp and a snapshot after each event. The script works offline, reads no Zendesk account and sends no replies. The sample uses the next calendar day, including weekends.

[Check the tests](../../tests/test_core.py) · [See how a lost confirmation is handled](../orchestration/) · [Back to the portfolio](../../)
