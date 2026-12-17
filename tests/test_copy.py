"""Check the sentences that visitors read against our writing rules.

    uv run --python 3.12 --with pytest python -m pytest tests/test_copy.py

A line of copy answers the question in its own heading. It never answers an objection that nobody raised, such as "It doesn't grade their work." It says what the
system does, and it never apologizes for a step that comes later, as in "Nobody has built one yet."
"""
import html
import re
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
BLOCK = r"</?(?:p|h[1-6]|li|td|th|dt|dd|small|figcaption|section|div|header|figure|a|b)\b[^>]*>"
NOT = r"(?:n't| not| never)"
RULES = [
    ("It answers an objection that nobody raised. Say what the thing does, and stop.", [
        rf"\b(?:it|this|that|they|these|we|(?:the|a|each|our) \w+) (?:do|does|is|are|will|wo|would){NOT} (?:\w+ )?(?:grad|judg|rat|rank|scor|critici|blam|mark|claim|mean|about|meant|intended|a (?:judg|critic|verdict|rank|rating|comment))\w*",
        r"\b(?:isn't|is not|aren't|are not) (?:a )?(?:judg|critic|verdict|comment)\w*",
        r"\bnobody (?:types?|makes? (?:it|them) up|picks?)\b",
        r"\b(?:to be clear|don't worry|no offen[cs]e|not to say|that said)\b",
    ]),
    ("It undermines our own work. Say what the thing does, or what comes next and how to help.", [
        r"\b(?:nobody|no one|no robot|no policy) (?:has|had|have) (?:\w+ )?(?:built|made|printed|tested|tried|measured|written|run|recorded|designed|compared|proved|done)\b",
        rf"\b(?:has|have|is|are|was|were|we)(?:{NOT}| haven't| hasn't) (?:been )?(?:built|printed|tested|measured|proven|chosen)\b", r"\b(?:haven't|hasn't) (?:been )?(?:built|printed|tested|measured|proven|chosen)\b",
        r"\b(?:doesn't|does not|don't) exist\b", r"\bnothing (?:here|in it) (?:runs|has been)\b", r"\bestimates? until\b", r"\bstill have to\b", r"\bthis is a draft\b", r"\b(?:we are designing|haven't built) the first unit\b", r"\bnot a photo\b|\bnone of them is a photo\b",
    ]),
        ("It says nothing. Cut it, or give the fact.", [r"\bnearly every\b", r"\bthese are the only\b"]),
    ("It names somebody who means nothing to a visitor.", [r"\bthe owner\b"]),
    ("Split it into two sentences.", [r";(?=\s)"]),
    ("It explains a label, or tells it backwards. Say the fact itself, as you would to a friend, or let the label stand alone.", [
        r"\b(?:mark|marks|label|labels|badge|badges|tag|color|colour)s? (?:on|beside|next to) (?:each|every) \w+ (?:says?|tells?|shows?)\b", r"\bsays (?:which|how to|what)\b", r"\b(?:join|joins) this (?:page|list)\b", r"\bby itself is the\b|\bis the \w+(?: of \w+)? by itself\b",
    ]),
]


def words(markup):
    """What a page says, with a stop after each block of text."""
    text = re.sub(r"<!--.*?-->|<svg.*?</svg>|<pre.*?</pre>|<code.*?</code>", " ", markup, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", re.sub(BLOCK, " | ", text))))


def wrong(text, rules=RULES):
    return [f"{m[0]!r}: {why}" for why, patterns in rules for p in patterns for m in re.finditer(p, text, re.I)]


def copy():
    for p in sorted((ROOT / "pages").glob("*.html")):
        yield p.name, words(p.read_text())
    yield "README.md", re.sub(r"```.*?```", "", (ROOT / "README.md").read_text(), flags=re.S)
    for p in sorted((ROOT / "catalog" / "published").glob("*/card.toml")):
        c = tomllib.loads(p.read_text())
        yield p.parent.name, " | ".join([c["says"], c.get("ran", ""), c.get("also", ""), *(m.get("note", "") for m in c.get("mark", [])), *(g.get(k, "") for g in c["group"] for k in ("why", "start", "unsuited"))])
    shared = tomllib.loads((ROOT / "catalog" / "changes.toml").read_text())
    yield "changes.toml", " | ".join(v for rows in shared.values() for row in rows for v in row.values() if isinstance(v, str))


@pytest.mark.parametrize("text", [pytest.param(t, id=n) for n, t in copy()])
def test_the_copy_follows_the_rules(text):
    assert not wrong(text)


@pytest.mark.parametrize("page", sorted((ROOT / "pages").glob("*.html")), ids=lambda p: p.stem)
def test_a_heading_says_something(page):
    """A heading states its point. It never asks a question that the page then has to answer."""
    heads = [words(m[0]).strip(" |") for m in re.finditer(r"<h[1-3][^>]*>.*?</h[1-3]>", page.read_text(), re.S)]
    assert not [h for h in heads if h.endswith("?")]


@pytest.mark.parametrize("path", [*sorted((ROOT / "docs").glob("*.md")), *[ROOT / f for f in ("SECURITY.md", "CONTRIBUTING.md", "results/README.md", "site/img/README.md", "site/wiring.html")], *sorted((ROOT / "site" / "js").glob("*.js"))], ids=lambda p: p.name)
def test_the_rest_never_undermines_the_work(path):
    assert not wrong(re.sub(r"\s+", " ", path.read_text()), RULES[1:2])


@pytest.mark.parametrize("line", ["One letter says how much MÖBIUS helps. It doesn't grade their work.", "It doesn't grade the work itself.", "We don't mark a task down for its height.",
                                  "This isn't a judgement of the authors.", "build.py works out every score, and nobody types one in.", "Nobody has built one yet.", "The controller's software doesn't exist yet.",
                                  "We are designing the first unit, and the films are animations.", "We haven't measured that yet.", "Nearly every task we graded fits.", "The mark on each part says which sizes use it.", "The files join this page when our first Mini runs."])
def test_it_finds_a_line_to_cut(line):
    assert wrong(line)


@pytest.mark.parametrize("line", ["MÖBIUS does the reset, or the next task undoes the last one.", "The controller's software comes next.", "MÖBIUS says so when nobody answers.",
                                  "The tall bin doesn't fit the turntable."])
def test_it_leaves_a_plain_fact_alone(line):
    assert not wrong(line)
