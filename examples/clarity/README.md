# Operating Clarity · Evaluating AI Recommendations

**Sales says the deal is closed. Onboarding is waiting for the signed scope. The customer wants a start date.**

I turned my book, *What Chaos Is Really Costing Your Company*, into a seven-question rubric and a ChatGPT app. The hard part is deciding what an AI recommendation can say when the team has only part of the story.

[Try the interactive rubric](https://portfolio.jenniferpick.com/operating-clarity) · [Visit Operating Clarity](https://operating-clarity.com/) · [Inspect the evaluator](./evaluate.py)

## Can the Report Claim 90 Minutes Lost?

<details>
<summary>First review · Only the team’s account is available</summary>

The delay is plausible. Its duration is unknown. Leave the total blank and ask the implementation lead to record the time between each closed sale and receipt of the signed scope.

</details>

<details>
<summary>Second review · Three handoffs took 30, 45 and 15 minutes</summary>

The records support 90 minutes across those three handoffs. A monthly total or a dollar figure would need additional evidence. The implementation lead still owns the review.

</details>

## What the Evaluator Checks

```mermaid
flowchart TD
    A["Structured recommendation"] --> B{"Right review and verifier?"}
    B -->|No| C["Return for revision"]
    B -->|Yes| D{"Records available?"}
    D -->|Yes| E["Recalculate the total"]
    D -->|No| F["Require a blank total and a measurement plan"]
    E --> G{"Evidence and approval checks pass?"}
    F --> G
    G -->|No| C
    G -->|Yes| H["Manager reviews the draft"]
```

The full rubric covers **432 combinations** across eight symptoms, nine operating areas and six technology choices. This public example isolates a single handoff scenario. It checks four fictional drafts against labeled expectations, including a draft that tries to skip approval. The app’s underlying scoring method stays private.

```bash
python3 -m examples clarity
```

The evaluator runs offline on structured fields. It makes no model calls. The [tests](../../tests/test_core.py) also distinguish a measured zero from missing evidence.

[Explore the other examples](../) · [Back to the portfolio](../../)
