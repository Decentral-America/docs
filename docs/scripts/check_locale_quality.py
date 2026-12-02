#!/usr/bin/env python3
"""Lint the machine-translated catalogs, to focus the native-speaker review (ECO-406).

Usage, from the repository root:

  check_locale_quality.py [--report-only] [--list N] [--markdown] [locales_dir] [locale ...]

Errors are mechanical breakage in a translated (not fuzzy) message:
  markup       roles, link targets, code literals or URLs differ from the English
  name         a name glossary.csv never translates is gone (or a third-party one appears)
  placeholder  {placeholders}, % directives, |substitutions|, HTML tags, bare URLs
               or :math: bodies differ, or an engine placeholder (ZQ0, X0X) is left over
  mistranslation  a known wrong rendering of a glossary term (WRONG below)

Warnings are heuristics a reviewer has to judge:
  glossary     the English uses a glossary term and the translation does not use the
               locale's fixed rendering (matched by word stem, so inflections pass)
  name-count   a never-translated name appears fewer times than in the English

It exits 1 when there are errors, unless --report-only. It never says a translation
is good: only a reviewer can (docs/locales/PUBLISHED).
"""
from __future__ import annotations

import argparse
import collections
import csv
import pathlib
import re
import sys
import unicodedata

from babel.messages.pofile import read_po

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from translate_catalogs import PLACEHOLDER, format_problem  # noqa: E402
from translations import SPAN, catalogs, kept_names, locale_dirs, markup_problem, spans, term_problem  # noqa: E402

LOCALES_DIR = pathlib.Path(__file__).resolve().parent.parent / "locales"
ERRORS = ("markup", "name", "placeholder", "mistranslation")
WARNINGS = ("glossary", "name-count")
# The sections ECO-406 asks a reviewer to read at least.
REVIEW_SECTIONS = {"Getting Started": "09_user-guides", "Node Guide": "05_node-guide", "Building Apps": "04_building-apps"}

URL = re.compile(r"https?://[A-Za-z0-9\-._~:/?#@!$&*+;=%]*[A-Za-z0-9/#=_\-]")
HTML = re.compile(r"</?(?:a|b|i|br|em|strong|code|span|sub|sup|div|p)\b[^<>]*>")
SUBSTITUTION = re.compile(r"(?<![\w|])\|\w[^|\n]*?\|(?![\w|])")
LEFTOVER = re.compile("ZQ\\d+|\\bX\\d+X\\b|[\ue000\ue001]")
MARKDOWN_LINK = re.compile(r"\]\([^)\s]+\)")
IDENTIFIER = re.compile(r"\b(?:[a-z]+[A-Z]\w*|[A-Z][a-z]+[A-Z]\w*|\w+[._]\w+(?:[._]\w+)*|\w+\(\))")

# Renderings that are wrong wherever the English says the term: the engine picked
# another sense of the word. Only unambiguous ones belong here.
WRONG = {
    "faucet": {
        "ar": r"الفوكيت|الفاصلة|فوكيت",
        "bn": r"উজ্জ্বলতা|ফেউ",
        "de": r"(?i:wasserhahn)",
        "es": r"(?i:\bgrifos?\b)",
        "fr": r"(?i:\brobinets?\b)",
        "hi": r"(?<![\u0900-\u097f])(?:नल|टोंटी)",
        "ja": r"蛇口|蛇の|コック",
        "pt": r"(?i:\btorneiras?\b)",
        "ru": r"(?i:фосет|фауцет)",
        "zh": r"福塞特|福西特",
    },
}
# English uses of a glossary word that are not the term.
NOT_THE_TERM = re.compile(r"\bin order\b|\bin order to\b", re.IGNORECASE)


def glossary(locales_dir: pathlib.Path, locale: str) -> list[tuple[str, str]]:
    """(English term, locale rendering), longest English term first."""
    with (locales_dir / "glossary.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    keep = set(kept_names(locales_dir))
    terms = [(r["en"], r[locale]) for r in rows if r.get(locale) and r["en"] not in keep]
    return sorted(terms, key=lambda t: len(t[0]), reverse=True)


def prose(text: str, names: list[str]) -> str:
    """The English words of a message: no code, role targets, URLs, names or identifiers."""
    text = SPAN.sub(" ", text)
    text = MARKDOWN_LINK.sub("] ", text)
    text = URL.sub(" ", text)
    for name in sorted(names, key=len, reverse=True):
        text = text.replace(name, " ")
    return NOT_THE_TERM.sub(" ", IDENTIFIER.sub(" ", text))


def fold(text: str, locale: str) -> str:
    text = text.casefold()
    if locale in {"de", "es", "fr", "pt", "ru"}:      # accents and umlauts move in plurals
        text = "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c))
    elif locale == "ar":                              # harakat and the article
        text = "".join(c for c in text if not unicodedata.combining(c)).replace("ال", "")
    return text


def uses(msgstr: str, rendering: str, locale: str) -> bool:
    """Whether msgstr uses the rendering, allowing inflected word endings."""
    text = fold(msgstr, locale)
    if locale in {"zh", "ja"}:
        return fold(rendering, locale).replace(" ", "") in text.replace(" ", "")
    for word in re.split(r"[\s\-]+", fold(rendering, locale)):
        stem = word[: max(3, len(word) - 2)] if len(word) > 4 else word
        if stem not in text:
            return False
    return True


def english_terms(msgid: str, terms: list[tuple[str, str]], names: list[str]) -> list[tuple[str, str]]:
    """The glossary terms the English uses; `block reward` does not also count as `block`."""
    text = prose(msgid, names)
    found = []
    for term, rendering in terms:
        pattern = re.compile(rf"(?<![\w-]){re.escape(term)}(?:e?s)?(?![\w-])", re.IGNORECASE)
        if pattern.search(text):
            found.append((term, rendering))
            text = pattern.sub(" ", text)
    return found


def placeholder_problem(msgid: str, msgstr: str, python_format: bool) -> str | None:
    if python_format and (found := format_problem(msgid, msgstr)):
        return found
    if LEFTOVER.search(msgstr) and not LEFTOVER.search(msgid):
        return f"engine placeholder left over: {LEFTOVER.search(msgstr).group(0)!r}"
    checks = (
        ("{placeholders}", lambda t: PLACEHOLDER.findall(SPAN.sub(" ", t))),
        ("|substitutions|", SUBSTITUTION.findall),
        ("HTML tags", HTML.findall),
        ("URLs", URL.findall),
        (":math: bodies", lambda t: [body for role, body in spans(t)[0] if role == "math"]),
    )
    for label, find in checks:
        want, got = sorted(find(msgid)), sorted(find(msgstr))
        if want != got:
            return f"{label} differ: {want} vs {got}"
    return None


def lint_message(msgid: str, msgstr: str, locale: str, terms: list[tuple[str, str]], names: list[str],
                 python_format: bool = False) -> list[tuple[str, str]]:
    out = []
    if found := markup_problem(msgid, msgstr):
        out.append(("markup", found))
    if found := term_problem(msgid, msgstr, names):
        out.append(("name", found))
    if found := placeholder_problem(msgid, msgstr, python_format):
        out.append(("placeholder", found))
    if msgstr == msgid:                                # kept in English (code, a title): nothing to judge
        return out
    plain_str = URL.sub(" ", SPAN.sub(lambda m: " " if m.group("literal") else m.group(0), msgstr))
    for term, rendering in english_terms(msgid, terms, names):
        wrong = WRONG.get(term, {}).get(locale)
        if wrong and (hit := re.search(wrong, plain_str)):
            out.append(("mistranslation", f"'{term}' rendered '{hit.group(0)}', glossary: '{rendering}'"))
        elif not uses(msgstr, rendering, locale):
            out.append(("glossary", f"'{term}' is not rendered '{rendering}'"))
    english = SPAN.sub(" ", msgid)
    for name in [*names, "dApp"] if "dApp" not in names else names:
        pattern = rf"(?<![\w.]){re.escape(name)}"
        want, got = len(re.findall(pattern, english)), SPAN.sub(" ", msgstr).count(name)
        if got < want:
            out.append(("name-count", f"'{name}' appears {got} time(s), {want} in the English"))
    return out


def lint_locale(locales_dir: pathlib.Path, locale: str) -> list[tuple[str, str, int, str, str]]:
    """(catalog, source file, line, kind, detail) for every finding in a locale."""
    names = kept_names(locales_dir)
    terms = glossary(locales_dir, locale)
    findings = []
    for path in catalogs(locales_dir / locale):
        with path.open("rb") as f:
            catalog = read_po(f)
        for message in catalog:
            if not message.id or not message.string or message.fuzzy or isinstance(message.id, tuple):
                continue
            source, line = message.locations[0] if message.locations else ("?", 0)
            for kind, detail in lint_message(message.id, message.string, locale, terms, names, message.python_format):
                findings.append((path.stem, source.replace("../../", ""), line, kind, detail))
    return findings


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("locales_dir", nargs="?", type=pathlib.Path, default=LOCALES_DIR)
    parser.add_argument("locale", nargs="*", help="locales to lint (default: all)")
    parser.add_argument("--report-only", action="store_true", help="exit 0 even with errors")
    parser.add_argument("--list", type=int, default=0, metavar="N", help="print up to N findings per locale and kind")
    parser.add_argument("--markdown", action="store_true", help="print the counts as a table")
    args = parser.parse_args(argv[1:])
    locales = args.locale or [d.name for d in locale_dirs(args.locales_dir)]
    kinds = ERRORS + WARNINGS
    if args.markdown:
        print("| Locale | " + " | ".join(kinds) + " |")
        print("|---|" + "---:|" * len(kinds))
    errors = warnings = 0
    for locale in locales:
        findings = lint_locale(args.locales_dir, locale)
        count = collections.Counter(f[3] for f in findings)
        errors += sum(count[k] for k in ERRORS)
        warnings += sum(count[k] for k in WARNINGS)
        if args.markdown:
            print(f"| `{locale}` | " + " | ".join(str(count[k]) for k in kinds) + " |")
        else:
            print(f"{locale}: " + ", ".join(f"{k} {count[k]}" for k in kinds))
        shown = collections.Counter()
        for _, source, line, kind, detail in findings:
            if shown[kind] < args.list:
                shown[kind] += 1
                print(f"  {kind} {source}:{line}: {detail}")
    print(f"\n{len(locales)} locale(s): {errors} error(s), {warnings} warning(s)")
    return 1 if errors and not args.report_only else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
