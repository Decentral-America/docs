# Native-speaker review checklist (ECO-406)

Nothing here is reviewed yet. `scripts/check_locale_quality.py` only finds mechanical breakage and likely glossary slips.

For each locale, a native or fluent reviewer:

1. Reads Getting Started (`09_user-guides`), the Node Guide (`05_node-guide`) and Building Apps (`04_building-apps`).
2. Judges the lint warnings: `python3 docs/scripts/check_locale_quality.py --list 200 docs/locales <code>` (from the repository root).
3. Checks that terms match `glossary.csv`, never-translated names stay in English, and sentences around replaced "faucet" terms agree in gender, article and case.
4. For ar, checks right-to-left rendering; for ja, zh, hi and bn, checks fonts and line breaks.
5. Fixes the `.po` catalogs, runs `docs/scripts/check_translations.sh` and the locale's `sphinx-build -W`.
6. Adds `<code>  # reviewed by <name>, <date>` to `PUBLISHED`.

## Sign-off

| Order | Locale | Getting Started | Node Guide | Building Apps | Reviewer, date |
|---|---|---|---|---|---|
| 1 | `es` | ☐ | ☐ | ☐ | |
| 2 | `zh` | ☐ | ☐ | ☐ | |
| 3 | `pt` | ☐ | ☐ | ☐ | |
| 4 | `fr` | ☐ | ☐ | ☐ | |
| 5 | `de` | ☐ | ☐ | ☐ | |
| 6 | `ru` | ☐ | ☐ | ☐ | |
| 7 | `ja` | ☐ | ☐ | ☐ | |
| 8 | `hi` | ☐ | ☐ | ☐ | |
| 9 | `ar` | ☐ | ☐ | ☐ | |
| 10 | `bn` | ☐ | ☐ | ☐ | |

## Lint findings (2026-12-02)

| Locale | markup | name | placeholder | mistranslation | glossary | name-count |
|---|---:|---:|---:|---:|---:|---:|
| `es` | 0 | 0 | 0 | 0 | 629 | 7 |
| `zh` | 0 | 0 | 0 | 0 | 1459 | 17 |
| `pt` | 0 | 0 | 0 | 0 | 609 | 3 |
| `fr` | 0 | 0 | 0 | 0 | 701 | 1 |
| `de` | 0 | 0 | 0 | 0 | 858 | 15 |
| `ru` | 0 | 0 | 0 | 0 | 1770 | 8 |
| `ja` | 0 | 0 | 0 | 0 | 959 | 17 |
| `hi` | 0 | 0 | 0 | 0 | 1206 | 14 |
| `ar` | 0 | 0 | 0 | 0 | 2263 | 10 |
| `bn` | 0 | 0 | 0 | 0 | 1820 | 6 |
