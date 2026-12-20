"""Review a static site map and test receipts before recommending a release."""
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

ORIGIN = "https://demo.example"
DEVICES = ("phone", "tablet", "desktop")
CHECKS = ("layout", "submission", "confirmation")


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.ids = set()
        self.links = []
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if attributes.get("id"):
            self.ids.add(attributes["id"])
        if tag == "a" and "href" in attributes:
            self.links.append(attributes["href"] or "")


def blockers(pages, receipts):
    """Inspect local links. Require independent test results for device behavior."""
    parsed = {path: Page(source) for path, source in pages.items()}
    if "/" not in parsed:
        yield "Missing homepage"
    for path, page in sorted(parsed.items()):
        for href in page.links:
            target = urlsplit(urljoin(ORIGIN + path, href))
            if target.netloc != urlsplit(ORIGIN).netloc:
                continue
            if target.path not in parsed:
                yield f"{path} → {href} | Missing page"
            elif target.fragment and target.fragment not in parsed[target.path].ids:
                yield f"{path} → {href} | Missing section"
    for device in DEVICES:
        for check in CHECKS:
            if receipts.get((device, check)) is not True:
                yield f"{device} | Verify {check}"


def report():
    pages = {"/": '<a href="/book#form">Book a visit</a>', "/book": '<form id="old"></form>'}
    receipts = {(device, check): True for device in DEVICES for check in CHECKS}
    receipts["phone", "confirmation"] = False
    yield from blockers(pages, receipts)
    pages["/book"] = '<form id="form"></form>'
    receipts["phone", "confirmation"] = True
    yield f"After correction and retest | {len(list(blockers(pages, receipts)))} blockers"


if __name__ == "__main__":
    print(*report(), sep="\n")
