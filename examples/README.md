# Eight Working Examples

Start with a decision a manager has to make. Open the walkthrough or run the Python example to see the evidence behind it.

[See every sample result](./results.md) · [Core tests](../tests/test_core.py) · [Operations tests](../tests/test_operations.py) · [Portfolio](../)

## Run Locally

Use Python 3.9 or later with IANA time zone data for America/New_York. These demonstrations use the standard library and fictional records. They do not require accounts or API credentials. If your Python installation lacks time zone data, install the `tzdata` package in your environment.

```bash
git clone https://github.com/jpick-byte/GCom-Pro.git
cd GCom-Pro
python3 -m examples
python3 -m unittest discover -s tests -v
```

For one example, run `python3 -m examples` followed by its name. The first three include detailed walkthroughs.

| Name | Walkthrough | Question |
| --- | --- | --- |
| `support` | [Zendesk nightly audit](./support/) | Which customers are still waiting for a promised reply? |
| `clarity` | [Operating Clarity](./clarity/) | Can the records support the recommendation? |
| `workflow` | [AI agent orchestration](./orchestration/) | What happens if a confirmation goes missing? |

## Executive Scheduling

A creative director has a three-hour morning window and two existing meetings. The assistant compares busy intervals in UTC, preserves a ten-minute buffer and proposes **11:10 a.m. Eastern** for a half-hour review. A full hour won’t fit. The next step is to request a wider window. No calendar event is created.

Run `python3 -m examples calendar` · [Scheduling code](./scheduling.py)

## CRM Lead Routing

A current client requests integration help twice through the same form submission. The account stays with Client Success, which can involve Solutions without creating a second follow-up. A separate request with no permission for outreach stays on hold. This local example produces a list of decisions and leaves the CRM untouched.

Run `python3 -m examples crm` · [Routing code](./lead_routing.py)

## Website Release Review

The booking link points to a section that was renamed. A phone test also shows the confirmation failed. The checker inspects the sample HTML and waits for separate layout, submission and confirmation results for phone, tablet and desktop. It reads supplied test results and performs no browser automation.

Run `python3 -m examples qa` · [Release checks](./website_qa.py) · [See a launch plan in Asana](https://portfolio.jenniferpick.com/operations)

## Customer Onboarding

Once Sales delivers the signed scope, the administrator can arrange account access while Enablement prepares training. Implementation can start the first workflow when both are ready. The dependency check catches circular plans and milestones marked complete too early.

Run `python3 -m examples onboarding` · [Milestone code](./onboarding.py) · [Onboarding case study](https://portfolio.jenniferpick.com/case-studies)

## Interactive Brand Studio

A homeowner wants a garden consultation. Change the hero photo from a garden to a patio and the objective, palette and type stay in place. The in-memory model rejects edits from an older version so they cannot overwrite newer choices. Try the visual design controls in the separate online studio.

Run `python3 -m examples studio` · [Revision code](./brand_studio.py) · [Try the Design Studio](https://portfolio.jenniferpick.com/web-design)

[Back to Jennifer’s portfolio](../)
