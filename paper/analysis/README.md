# Section IV analysis

Three scripts, each reading the four per-product CSVs in `../../phase-a/`
at content revision `63db46f8`. `ubuntu2404` uses the 2026-12-03 measurement,
so that all four products are read at one revision; the 2026-12-04
re-measurement belongs to Section III-J.

| Script | Produces |
| --- | --- |
| `results_headline.py` | Tables 1, 2, 3, 5, 6 — per-product coverage, status and cause distributions, cross-product join, CIS partition |
| `results_crossproduct.py` | Section IV-C detail — the 38 inconsistent rules, the 193 never-covered rules, subsystem clustering |
| `results_config_restrictions.py` | Table 4 detail — the deny-lists and allow-lists behind the 39 configuration-restricted pairs |

Run with `python3 -I <script>`.
