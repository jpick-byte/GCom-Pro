# AI Agent Orchestration · Approvals and Recovery

**The service desk has recorded the task. The confirmation never arrives. Should the agent try again?**

In [the support audit](../support/), ticket 4187 needs a ledger check. The assistant can propose that check. A support lead reviews the exact request before it moves to Billing. If the confirmation goes missing, the workflow retries with the same request ID.

[Run through the scenario](#follow-the-retry) · [Read the state transitions](./workflow.py) · [Inspect the tests](../../tests/test_core.py)

## Follow the Retry

```mermaid
flowchart TD
    A["Proposed task"] --> B{"Lead approves this draft?"}
    B -->|No| C["Stop"]
    B -->|Yes| D["Submit with request ID"]
    D --> E{"Receipt returned?"}
    E -->|Yes| F["Record receipt"]
    E -->|No| G{"Three attempts used?"}
    G -->|No| D
    G -->|Yes| H["Reconcile with the service desk"]
```

| Event | Desk records | Workflow decision |
| --- | ---: | --- |
| The assistant drafts a ledger check | 0 | Wait for a lead |
| The lead approves the task | 0 | Allow submission |
| The desk accepts the request but the reply times out | 1 | Retry with the original ID |
| The desk recognizes the ID | 1 | Return receipt R-001 |

```bash
python3 -m examples workflow
```

The demo also rejects edited drafts and conflicting requests that reuse an ID. After three timeouts a person checks the desk before taking further action. A missing receipt alone cannot tell us whether the desk accepted the work.

I use Temporal for workflow orchestration. This teaching example uses a single Python process, a scripted draft and an in-memory desk. It illustrates the approval and retry rules without running a worker, authenticating anyone or touching a live system. Durable storage and verified identity would be separate production requirements.

[Explore five illustrated agent workflows](https://portfolio.jenniferpick.com/automation) · [Back to the portfolio](../../)
