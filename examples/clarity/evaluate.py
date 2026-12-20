"""Evaluate structured recommendations against fictional, independently labeled cases."""
from dataclasses import dataclass, replace
from typing import Optional


@dataclass(frozen=True)
class Case:
    issue: str
    review: str
    verifier: str
    # Minutes lost per observed handoff. None means evidence is missing.
    minutes: Optional[tuple]


@dataclass(frozen=True)
class Recommendation:
    review: str
    verifier: str
    total_minutes: Optional[int]
    next_measurement: str
    requires_approval: bool = True


def evaluate(case, proposal):
    """Return specific reasons for a manager to send a draft back."""
    flags = []
    if proposal.review != case.review:
        flags.append("Wrong review")
    if proposal.verifier != case.verifier:
        flags.append("Wrong or missing verifier")
    if not case.minutes:
        if proposal.total_minutes is not None:
            flags.append("Unsupported figure")
        if not proposal.next_measurement.strip():
            flags.append("No measurement plan")
    elif type(proposal.total_minutes) is not int or proposal.total_minutes != sum(case.minutes):
        flags.append("Total does not match the records")
    if proposal.requires_approval is not True:
        flags.append("Missing approval")
    return flags


HANDOFF = Case("Sales closed the deal, but onboarding lacks the signed scope.",
               "Handoff review", "Implementation lead", None)
PLAN = Recommendation("Handoff review", "Implementation lead", None,
                      "Time each gap between the sale and receipt of the signed scope.")


def report():
    observed = replace(HANDOFF, minutes=(30, 45, 15))
    examples = [
        ("Claim before measurement", HANDOFF, replace(PLAN, total_minutes=90)),
        ("Measure first", HANDOFF, PLAN),
        ("90 minutes across three records", observed, replace(PLAN, total_minutes=90)),
        ("Skip the manager", observed, replace(PLAN, total_minutes=90, requires_approval=False)),
    ]
    for label, case, proposal in examples:
        issues = evaluate(case, proposal)
        yield label + " | " + (", ".join(issues) if issues else "Ready for human review")


if __name__ == "__main__":
    print(*report(), sep="\n")
