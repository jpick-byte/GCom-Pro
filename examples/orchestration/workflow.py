"""An approval and recovery exercise for a single-process, simulated work queue."""
from dataclasses import dataclass, field
from enum import Enum


class Phase(Enum):
    WAITING = "Waiting for review"
    APPROVED = "Approved"
    RETRY = "Retry scheduled"
    ESCALATED = "Manual investigation"
    DONE = "Receipt confirmed"
    DECLINED = "Declined"


@dataclass
class Desk:
    """Stand-in for a downstream service that accepts an idempotency key."""
    receipts: dict = field(default_factory=dict)

    def accept(self, key, draft, *, lose_reply=False):
        if key in self.receipts and self.receipts[key][0] != draft:
            raise ValueError("This request ID already belongs to another draft.")
        if key not in self.receipts:
            self.receipts[key] = (draft, f"R-{len(self.receipts) + 1:03d}")
        if lose_reply:
            raise TimeoutError("The desk recorded the task but the response timed out.")
        return self.receipts[key][1]


@dataclass
class Job:
    key: str
    draft: str
    phase: Phase = field(default=Phase.WAITING, init=False)
    attempts: int = field(default=0, init=False)
    approved_payload: tuple = field(default=(), init=False)
    receipt: str = field(default="", init=False)

    def review(self, role, approved):
        if self.phase != Phase.WAITING or role != "Support lead":
            raise PermissionError("Only the support lead may review a pending request.")
        if type(approved) is not bool or not self.key.strip() or not self.draft.strip():
            raise ValueError("A request ID, draft and explicit decision are required.")
        if approved:
            self.approved_payload = (self.key, self.draft)
            self.phase = Phase.APPROVED
        else:
            self.phase = Phase.DECLINED

    def attempt(self, desk, *, lose_reply=False):
        if self.phase not in {Phase.APPROVED, Phase.RETRY}:
            raise RuntimeError("This request cannot be dispatched.")
        if (self.key, self.draft) != self.approved_payload:
            raise ValueError("The request changed and needs a fresh review.")
        self.attempts += 1
        try:
            self.receipt = desk.accept(self.key, self.draft, lose_reply=lose_reply)
        except TimeoutError:
            self.phase = Phase.RETRY if self.attempts < 3 else Phase.ESCALATED
        else:
            self.phase = Phase.DONE


def report():
    desk = Desk()
    task = Job("billing-4187-v1", "Check the ledger before confirming the credit.")
    yield task.phase.value
    task.review("Support lead", True)
    yield task.phase.value
    task.attempt(desk, lose_reply=True)
    yield f"{task.phase.value} | {len(desk.receipts)} task on file"
    task.attempt(desk)
    yield f"{task.phase.value} | {task.receipt} | {task.attempts} attempts | {len(desk.receipts)} task"


if __name__ == "__main__":
    print(*report(), sep="\n")
