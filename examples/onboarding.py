"""Find the next actionable milestone on each branch of a client launch."""
from graphlib import TopologicalSorter

# Name -> (accountable role, prerequisites)
PLAN = {
    "Signed scope": ("Sales lead", ()),
    "Account access": ("Administrator", ("Signed scope",)),
    "Training plan": ("Enablement lead", ("Signed scope",)),
    "First workflow": ("Implementation lead", ("Account access", "Training plan")),
    "Customer acceptance": ("Client sponsor", ("First workflow",)),
}


def ready(completed, plan=PLAN):
    dependencies = {name: tasks for name, (_, tasks) in plan.items()}
    ordered = list(TopologicalSorter(dependencies).static_order())
    done = set(completed)
    if (done | set(ordered)) - set(plan):
        raise ValueError("Unknown milestone")
    for name in ordered:
        missing = set(dependencies[name]) - done
        if name in done and missing:
            raise ValueError(f"{name} is marked complete before its prerequisites")
        if name not in done and not missing:
            yield name, plan[name][0]


def report():
    for done in [("Signed scope",), ("Signed scope", "Training plan", "Account access")]:
        for name, owner in ready(done):
            yield f"{len(done)} complete | {name} | {owner}"


if __name__ == "__main__":
    print(*report(), sep="\n")
