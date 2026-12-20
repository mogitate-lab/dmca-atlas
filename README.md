# DMCA Atlas

A static, English-language index of the DMCA takedown notices that GitHub publishes in [github/dmca](https://github.com/github/dmca) (2011–present), by claimant, year and industry.
Independent; not affiliated with GitHub. Built with Astro and Observable Plot (charts are rendered to SVG at build time; no chart library is shipped to the browser).

## What is in this repository (and what is not)

| Publishable (in git) | Never published (git-ignored) |
|---|---|
| `src/`, `scripts/`, `public/`, `astro.config.mjs`, `package*.json` | `pipeline/work/` — clones of github/dmca and github/transparency and every intermediate file (`recs*.json`, `N_*.json`, logs) that carries notice-derived text |
| `pipeline/*.py`, `pipeline/run_pipeline.sh` (the stages that read the clone) | `curation/private/` — the list of individuals and unidentified products that are shown only as one combined line, and `private_rules.py` (merge rules that mention those names; the public scripts load it if present) |
| `curation/claimants.public.json` (the 100 named organizations: display name, industry, parent + source, notes) | `node_modules/`, `dist/` |
| `curation/events.json` | |
| `src/data/*.json` — aggregated counts, dates, official file paths (**no notice text, no contact data, no names of individuals**) | |

Run `git add -n .` before the first commit and check that nothing from the right-hand column appears.

## Quick start

```bash
npm install
npm run build        # -> dist/ (about 140 pages, 4 MiB), also writes dist/_headers and robots.txt
python3 scripts/leakcheck.py   # fails if notice phrases, e-mail addresses or private names are found in dist/
npm run preview
```

## Regenerating the data

```bash
npm run data         # = bash pipeline/run_pipeline.sh
UPDATE=1 npm run data   # also pulls the latest commits of both source repositories first
```

Needs `python3`, `git` and network access on the first run (it clones `github/dmca` and `github/transparency` into `pipeline/work/`; set `DMCA_REPO` / `TRANSPARENCY_REPO` to use existing clones).
Stages: parse file names → extract hints → normalize names → count repositories → candidate attribution → merge rules → final attribution → `build_site_data.py`, which writes only aggregates into `src/data/`.
Without `curation/private/grouped_names.json` the individuals/products simply stay inside "All other claimants" (a warning is printed); the public pages never name them either way.
When new large claimants appear in the data they are **not** added to the named list automatically: edit `curation/claimants.public.json` after checking them by hand.

## Settings (`src/config.mjs`, or environment variables)

| Setting | Env | Notes |
|---|---|---|
| `siteUrl` | `SITE_URL` | default `https://dmca-atlas.pages.dev` (not registered yet) |
| `repoUrl` | `REPO_URL` | **placeholder** `https://github.com/REPLACE-ME/dmca-atlas`; the corrections link is `<repoUrl>/issues` |
| `goatcounterCode` | `GOATCOUNTER_CODE` | empty = no analytics script is emitted and the CSP does not allow GoatCounter |

`npm run build:release` refuses to build while `repoUrl` is still the placeholder or `goatcounterCode` is empty.

## Hosting (Cloudflare Pages, static)

Build command `npm run build`, output directory `dist`. Free-tier limits: 20,000 files and 25 MiB per file (this site: about 150 files, largest file about 0.13 MiB; `postbuild` checks this on every build). `dist/_headers` carries the CSP and cache rules.

## Data sources and licenses

* github/dmca: no license stated. Only facts are used (file names, dates, counts, links); no notice text.
* github/transparency (official monthly CSV, used only to validate counts): CC BY 4.0, attribution on `/about/`.
* Inter (SIL OFL 1.1), Astro (MIT), Observable Plot (ISC), jsdom (MIT, build only).
* License for this repository's code and data: **not chosen yet**.
