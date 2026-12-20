# Sample Results

These are offline runs with fictional data. The warnings are intentional test cases. They show which actions need review.

## [Zendesk Nightly Ticket Audit](./support/)

```text
24 tickets | 2 urgent | 3 for review | 19 with no alert
4187  Urgent  Billing Lead  Nov 17, 09:00 EST  Missed promise, Repeat follow-ups, No reply owner
4190  Urgent  Identity Specialist  Nov 17, 09:00 EST  Missed promise, Repeat follow-ups
4195  Review  Billing Specialist  Nov 17, 11:00 EST  Missed promise
4201  Review  Data Specialist  Nov 17, 11:00 EST  Repeat follow-ups
4206  Review  Provisioning Lead  Nov 17, 11:00 EST  No reply owner
```

## [Operating Clarity](./clarity/)

```text
Claim before measurement | Unsupported figure
Measure first | Ready for human review
90 minutes across three records | Ready for human review
Skip the manager | Missing approval
```

## [Agent Orchestration](./orchestration/)

```text
Waiting for review
Approved
Retry scheduled | 1 task on file
Receipt confirmed | R-001 | 2 attempts | 1 task
```

## [Executive Scheduling](./scheduling.py)

```text
30 minutes | Propose 11:10 EST for approval
60 minutes | Ask for a wider window
```

## [CRM Lead Routing](./lead_routing.py)

```text
E01 | Client Success | Consult Solutions through the account owner
E02 | Intake | Hold outreach
E03 | Implementation | Prepare a follow-up for review
```

## [Website Release Review](./website_qa.py)

```text
/ → /book#form | Missing section
phone | Verify confirmation
After correction and retest | 0 blockers
```

## [Customer Onboarding](./onboarding.py)

```text
1 complete | Account access | Administrator
1 complete | Training plan | Enablement lead
3 complete | First workflow | Implementation lead
```

## [Brand Studio](./brand_studio.py)

```text
Revision 1 | Orchid | Serif | Garden | Schedule a garden consultation
Revision 2 | Orchid | Serif | Patio | Schedule a garden consultation
```

[Reproduce these results](./) · [Back to the portfolio](../)
