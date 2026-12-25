# Kraków City Council naming acts from the public BIP

`naming_acts.json`: 312 adopted acts (1990-06-20 to 2026-12-17), 1264 provisions.
Source: https://www.bip.krakow.pl only (Rada Miasta Krakowa, terms 1-9).

## Method

| Step | Script | Result |
|---|---|---|
| 1 | `01_catalogue.py` | full act catalogue, 16189 acts (equal to the BIP total) |
| 2 | `02_select.py` | acts chosen by title; dropped titles are in `cache/title_excluded.json` |
| 3 | `03_crawl.py` | act pages, PDFs, bill (druk) pages, plus one hop to amending/amended acts |
| 4 | `04_extract.py`, `04b_druk_scans.py` | `text/<bip id>.txt`, `text/druk/`, PNG of unreadable bills |
| 5 | `05_parse.py` | one row per naming provision |
| 6 | `06_build.py` | matching, assertions, `naming_acts.json` |

`fetch.py` waits 0.8 s between requests, retries, caches to disk and stops on 403/429/captcha. Nothing was blocked and there were no request errors.
Hand-made inputs, all applied by step 6: `manual_rows.json` (rows the parser could not read, and rows removed because they are park regulations), `aliases.json` (reviewed spelling variants, each with a reason), `strikes.json` (provisions later struck, reworded or abolished).

Matching compares the full normalized name plus the object type. Ranks and titles may be dropped only if exactly one entity remains. Anything else stays unmatched with a reason in `match_reason`.

## Reading the data

- `action`: `names`, `renames`, `abolishes`, `amends`, `other`. `amends` covers rewording, strikes and descriptions of an existing street's course (`amend_kind`: `reword`, `strike`, `route`). **A `route` row is not a naming act.** `other` is a directional or policy provision.
- `later_modified_by`: the act that later struck, reworded or abolished the provision. If a name was struck or abolished, `legacy_ref` is null even if a street of that name exists today, because it was named again elsewhere.
- `number` is the BIP page number; `number_in_act_text` is filled in the 9 acts where the document itself shows another number. Cite the document.
- `quote` and `context_quote` are substrings of the text file after whitespace normalisation. `context_quote` is the introductory sentence of a list.
- `parsed`: `script` or `by_hand`. `other_acts_same_entity` lists other acts naming the same entity.
- A match means the name and type agree. The location was not compared with the geometry.

## Coverage by year

| Year | acts | names | renames | abolishes | amends | other | entities matched |
|---|---|---|---|---|---|---|---|
| 1990 | 3 | 0 | 27 | 0 | 0 | 0 | 26 |
| 1991 | 4 | 15 | 137 | 8 | 3 | 0 | 139 |
| 1992 | 3 | 9 | 0 | 0 | 0 | 1 | 8 |
| 1993 | 3 | 4 | 7 | 4 | 2 | 0 | 8 |
| 1994 | 4 | 8 | 28 | 1 | 2 | 0 | 34 |
| 1995 | 4 | 59 | 4 | 39 | 2 | 0 | 60 |
| 1996 | 8 | 109 | 10 | 54 | 10 | 0 | 107 |
| 1997 | 5 | 72 | 1 | 4 | 3 | 0 | 63 |
| 1998 | 2 | 49 | 1 | 0 | 0 | 0 | 42 |
| 1999 | 6 | 20 | 4 | 21 | 10 | 0 | 20 |
| 2000 | 7 | 31 | 2 | 7 | 27 | 0 | 31 |
| 2001 | 9 | 31 | 4 | 2 | 18 | 0 | 31 |
| 2002 | 5 | 12 | 1 | 2 | 15 | 0 | 13 |
| 2003 | 6 | 17 | 1 | 0 | 10 | 0 | 14 |
| 2004 | 11 | 16 | 2 | 0 | 4 | 0 | 15 |
| 2005 | 5 | 7 | 0 | 1 | 1 | 0 | 5 |
| 2006 | 9 | 12 | 2 | 0 | 1 | 1 | 8 |
| 2007 | 9 | 19 | 1 | 2 | 6 | 0 | 12 |
| 2008 | 4 | 5 | 2 | 2 | 1 | 0 | 4 |
| 2009 | 10 | 10 | 2 | 1 | 0 | 0 | 8 |
| 2010 | 4 | 6 | 1 | 0 | 2 | 0 | 4 |
| 2011 | 1 | 0 | 0 | 1 | 0 | 0 | 0 |
| 2012 | 3 | 4 | 1 | 0 | 0 | 0 | 5 |
| 2013 | 7 | 11 | 0 | 0 | 0 | 0 | 8 |
| 2014 | 13 | 13 | 0 | 0 | 0 | 3 | 7 |
| 2015 | 3 | 5 | 0 | 1 | 0 | 1 | 3 |
| 2016 | 6 | 11 | 0 | 0 | 0 | 1 | 9 |
| 2017 | 7 | 9 | 6 | 0 | 0 | 0 | 11 |
| 2018 | 12 | 15 | 0 | 0 | 1 | 1 | 7 |
| 2019 | 7 | 15 | 0 | 0 | 0 | 1 | 8 |
| 2020 | 9 | 15 | 0 | 0 | 1 | 1 | 9 |
| 2021 | 14 | 21 | 0 | 0 | 0 | 0 | 8 |
| 2022 | 27 | 27 | 0 | 0 | 0 | 0 | 10 |
| 2023 | 23 | 23 | 0 | 0 | 0 | 0 | 13 |
| 2024 | 23 | 22 | 1 | 0 | 1 | 0 | 15 |
| 2025 | 19 | 19 | 0 | 0 | 0 | 0 | 8 |
| 2026 | 17 | 15 | 0 | 1 | 2 | 0 | 6 |

Distinct entities named or renamed: 769 (721 streets, 48 landmarks).

## Known gaps

- **Unmatched:** 201 of 981 names/renames rows have no entity, mostly squares (skwer), parks and streets absent from the local data.
- **Before June 1990:** names given by the former Rada Narodowa are outside this source. They appear only when a later act cites them.
- **Catalogue numbers missing on BIP:** 271 (term 1), 1012 (term 3), 1094-1095 (term 6), 2628 and 2754 (term 7), 225 (term 9). Subject unknown.
- **Selection is by title.** A naming provision in an act whose title does not mention names would be missed unless a related act links to it.
- **Justifications:** 144 acts have text; 23 have only scanned or garbled bills (`scan_needs_ocr`, PNG paths in `justification_scans`); 145 have no bill link on BIP (all acts before 2015).
- **Scanned act:** `text/manual_12651.txt` (2k0914, 1997-11-19) was transcribed by reading the page images.
- **Glyph damage:** `Ŝ` was replaced with `ż` in 2006-2010 PDFs, and three glyphs were repaired in act 15683. Some capital `Ż` still read `ś` (for example `al. śubrowej`). One abolished name in act 12343 is illegible.
- **Ambiguous:** Park im. Wisławy Szymborskiej exists twice in the local data (`streets:szymborskiej`, `landmarks:park_szymborskiej_karmelicka`) and is left unmatched.

## Verification

- `06_build.py` asserts that every quote and context quote is in its text file, every date parses and every `legacy_ref` has an entity key. All pass.
- 25 random provisions (seed 2024) were compared by hand with the surrounding text: action, names and matched entity were correct in all 25.
