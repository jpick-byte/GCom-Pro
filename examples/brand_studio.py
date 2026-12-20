"""Save design choices separately from the approved discovery brief."""
from dataclasses import dataclass, replace
from typing import Optional


@dataclass(frozen=True)
class Brief:
    audience: str
    objective: str


@dataclass(frozen=True)
class Design:
    brief: Brief
    revision: int = 0
    palette: Optional[str] = None
    typeface: Optional[str] = None
    photo: Optional[str] = None


OPTIONS = {
    "palette": ("Grove", "Orchid", "Lagoon"),
    "typeface": ("Serif", "Sans Serif"),
    "photo": ("Garden", "Patio", "Path", "Pergola"),
}


def revise(design, expected_revision, **choices):
    if expected_revision != design.revision:
        raise ValueError("Load the latest choices before saving.")
    for key, value in choices.items():
        if key not in OPTIONS or value not in OPTIONS[key]:
            raise ValueError(f"Unrecognized selection for {key}")
    updated = replace(design, **choices)
    return design if updated == design else replace(updated, revision=design.revision + 1)


def report():
    draft = Design(Brief("Local homeowners", "Schedule a garden consultation"))
    selected = revise(draft, 0, palette="Orchid", typeface="Serif", photo="Garden")
    revised = revise(selected, 1, photo="Patio")
    for version in (selected, revised):
        yield (f"Revision {version.revision} | {version.palette} | {version.typeface} | "
               f"{version.photo} | {version.brief.objective}")


if __name__ == "__main__":
    print(*report(), sep="\n")
