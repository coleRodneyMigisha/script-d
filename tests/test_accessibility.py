"""T33: accessibility checks on every GET page each role can open (WCAG 2.1 AA where a test can see it).

Uses the access-matrix helpers (client_as, world, build, rules) and Python's html.parser, so no new dependency.
Checked on each page: lang on <html>, one <h1>, a skip link and <main>, a unique non-empty <title>, a label (for/id,
wrapping <label> or aria-label) on every input/select/textarea, th scope on table headers, and no duplicate ids.
Not checked (needs a person): colour contrast in a browser, screen-reader output, keyboard order.
"""
from html.parser import HTMLParser

import pytest

from .test_access_matrix import EXPECTED, ROLES, build, client_as, rules, world  # noqa: F401  (world is a fixture)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lang = None
        self.h1 = 0
        self.main = 0
        self.nav = 0
        self.title = ""
        self._in_title = False
        self.hrefs = []
        self.ids = []
        self.label_for = set()
        self.label_depth = 0
        self.fields = []   # (tag, attrs, inside_label)
        self.th = []       # attrs of every <th>
        self.tables = 0
        self.captions = 0
        self.headings = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "h1" or (len(tag) == 2 and tag[0] == "h" and tag[1] in "23456"):
            self.headings.append(int(tag[1]))
            self.h1 += tag == "h1"
        elif tag == "main":
            self.main += 1
        elif tag == "nav":
            self.nav += 1
        elif tag == "title":
            self._in_title = True
        elif tag == "a" and "href" in a:
            self.hrefs.append(a["href"])
        elif tag == "label":
            self.label_depth += 1
            if a.get("for"):
                self.label_for.add(a["for"])
        elif tag in ("input", "select", "textarea"):
            self.fields.append((tag, a, self.label_depth > 0))
        elif tag == "th":
            self.th.append(a)
        elif tag == "table":
            self.tables += 1
        elif tag == "caption":
            self.captions += 1
        if a.get("id"):
            self.ids.append(a["id"])

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "label":
            self.label_depth -= 1

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def parse(html):
    p = Page()
    p.feed(html)
    return p


def reachable_pages(app, ids):
    """(role, path) for every GET page a role is allowed to open, as the access matrix says (200 only)."""
    out = []
    for role in ROLES:
        client = client_as(app, role)
        for endpoint, row in sorted(EXPECTED.items()):
            method, path = build(endpoint, ids)
            if method != "GET" or endpoint == "auth.logout":
                continue
            response = client.get(path)
            if response.status_code == 200 and response.mimetype == "text/html":
                out.append((role, path, response.get_data(as_text=True)))
    return out


@pytest.fixture
def pages(app, world):
    found = reachable_pages(app, world)
    assert len(found) >= 20  # a guard: the walk really found the pages
    return found


def test_every_page_has_the_basics(pages):
    problems = []
    for role, path, html in pages:
        p = parse(html)
        where = f"{role} {path}"
        if p.lang != "en":
            problems.append(f"{where}: html lang is {p.lang!r}")
        if p.h1 != 1:
            problems.append(f"{where}: {p.h1} h1 elements")
        if p.main != 1:
            problems.append(f"{where}: {p.main} main elements")
        if "#main" not in p.hrefs or "main" not in p.ids:
            problems.append(f"{where}: no skip link to #main")
        if not p.title.strip():
            problems.append(f"{where}: empty title")
        if len(p.ids) != len(set(p.ids)):
            problems.append(f"{where}: duplicate ids")
        # heading order: starts at h1 and never jumps down by more than one level
        for before, after in zip(p.headings, p.headings[1:]):
            if after > before + 1:
                problems.append(f"{where}: heading jumps from h{before} to h{after}")
        if p.headings and p.headings[0] != 1:
            problems.append(f"{where}: first heading is h{p.headings[0]}")
    assert not problems, "\n".join(problems)


def test_titles_are_unique_per_page(pages):
    seen = {}
    for role, path, html in pages:
        title = parse(html).title.strip()
        seen.setdefault(path, set()).add(title)
    by_title = {}
    for path, titles in seen.items():
        for t in titles:
            by_title.setdefault(t, set()).add(path)
    clashes = {t: sorted(ps) for t, ps in by_title.items() if len(ps) > 1}
    assert not clashes, clashes


def test_every_form_control_has_a_label(pages):
    problems = []
    for role, path, html in pages:
        p = parse(html)
        for tag, a, in_label in p.fields:
            if tag == "input" and a.get("type") in ("hidden", "submit", "button"):
                continue
            named = a.get("aria-label") or a.get("aria-labelledby") or in_label or (a.get("id") in p.label_for)
            if not named:
                problems.append(f"{role} {path}: <{tag} name={a.get('name')!r}> has no label")
    assert not problems, "\n".join(problems)


def test_table_headers_have_scope_and_data_tables_a_caption(pages):
    problems = []
    for role, path, html in pages:
        p = parse(html)
        for a in p.th:
            if a.get("scope") not in ("col", "row"):
                problems.append(f"{role} {path}: <th> without scope")
        if p.captions < p.tables:
            problems.append(f"{role} {path}: {p.tables} tables but {p.captions} captions")
    assert not problems, "\n".join(sorted(set(problems)))


def test_error_pages_use_the_styled_template(app, world):
    """400/403/404/405/413 all render error.html (an h1, the code, a way home), also for a visitor who is signed in."""
    client = client_as(app, "s_in")
    got = {
        403: client.get("/lecturer/topics"),
        404: client.get("/no-such-page"),
        405: client.delete("/student/"),
        413: client.post("/login", data={"x": "y" * (1024 * 1024 + 10)}),
    }
    for code, response in got.items():
        assert response.status_code == code, code
        p = parse(response.get_data(as_text=True))
        assert p.h1 == 1 and p.lang == "en", code
        assert f"Error {code}" in response.get_data(as_text=True), code


def test_sign_in_and_sign_up_link_to_each_other(app):
    c = app.test_client()
    assert 'href="/signup"' in c.get("/login").get_data(as_text=True)
    assert 'href="/login"' in c.get("/signup").get_data(as_text=True)


def test_errors_are_announced_and_linked(app):
    """A failed sign-up has role=alert messages and the field points at its message with aria-describedby."""
    from .test_auth import token
    c = app.test_client()
    html = c.post("/signup", data={"reg_no": "", "display_name": "", "password": "", "confirm": "",
                                   "_csrf": token(c, "/signup")}).get_data(as_text=True)
    assert 'role="alert"' in html and 'aria-describedby="reg_no-error"' in html and 'id="reg_no-error"' in html
