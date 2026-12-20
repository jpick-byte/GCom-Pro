"""Plan CRM work from fictional inquiries. No contact information or outreach."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Inquiry:
    event: str
    account: str
    service: str
    permission: bool


TEAMS = {"onboarding": "Implementation", "integration": "Solutions", "training": "Enablement"}


def route(inquiries, owners):
    """An assigned account keeps its owner, even when another team is requested."""
    seen = {}
    assigned = dict(owners)
    for lead in inquiries:
        if not lead.event.strip() or not lead.account.strip():
            raise ValueError("Missing submission or account ID")
        if lead.event in seen:
            if seen[lead.event] != lead:
                raise ValueError("Conflicting submissions share an event ID")
            continue
        seen[lead.event] = lead
        team = TEAMS.get(lead.service)
        owner = assigned.get(lead.account)
        if lead.permission is not True:
            action = "Hold outreach"
        elif not team:
            action = "Clarify service"
        elif owner and owner != team:
            action = f"Consult {team} through the account owner"
        else:
            action = "Prepare a follow-up for review"
            assigned[lead.account] = team
        yield lead.event, owner or assigned.get(lead.account, "Intake"), action


def report():
    lead = Inquiry("E01", "A1", "integration", True)
    requests = [lead, lead, Inquiry("E02", "A2", "training", False),
                Inquiry("E03", "A3", "onboarding", True)]
    for result in route(requests, {"A1": "Client Success"}):
        yield " | ".join(result)


if __name__ == "__main__":
    print(*report(), sep="\n")
