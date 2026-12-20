"""Run all eight demonstrations, or select one by name."""
import argparse
from .support import audit
from .clarity import evaluate
from .orchestration import workflow
from . import scheduling, lead_routing, website_qa, onboarding, brand_studio

DEMOS = {
    "support": ("Zendesk nightly audit", audit.report),
    "clarity": ("Operating Clarity", evaluate.report),
    "workflow": ("Agent orchestration", workflow.report),
    "calendar": ("Executive scheduling", scheduling.report),
    "crm": ("Lead routing", lead_routing.report),
    "qa": ("Website release review", website_qa.report),
    "onboarding": ("Customer onboarding", onboarding.report),
    "studio": ("Brand studio", brand_studio.report),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("demo", nargs="?", choices=DEMOS)
    name = parser.parse_args().demo
    for key in [name] if name else DEMOS:
        title, report = DEMOS[key]
        print(f"\n{title}")
        for line in report():
            print(f"  {line}")


if __name__ == "__main__":
    main()
