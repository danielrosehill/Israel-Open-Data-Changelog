# Method, API behaviour and caveats

Verified against the live portal on **2026-07-27**. Everything here was confirmed
by request unless marked *inferred*.

## Nothing is scraped

The whole changelog comes from one CKAN endpoint. `package_search` accepts a
`sort` parameter and honours creation order:

```
GET https://data.gov.il/api/3/action/package_search?rows=1000&start=0&sort=metadata_created%20desc
```

The response echoes back `"sort": "metadata_created desc"`, which is how you can
tell the parameter was accepted rather than silently ignored.

- `rows` is capped at **1000** per request — paginate with `start=`.
- 1197 datasets at the time of writing, so the full pull is two requests.
- **`fl` (field list) is not supported and returns HTTP 500**, not a 400 with an
  error body. If a request suddenly 500s, suspect an unsupported parameter before
  suspecting an outage.

## `metadata_created` is trustworthy here

This is the load-bearing assumption, and it was checked before anything was built,
because government CKAN instances frequently bulk-import their whole catalogue on
migration day and flatten the real publication history.

On data.gov.il it holds up:

- **0 of 1197** datasets are missing `metadata_created`.
- Timestamps are microsecond-resolution and land minutes apart within a publishing
  session (e.g. three Judicial Authority datasets at 12:24, 12:27, 12:29 on
  2026-07-15) — real individual publication events.
- Additions spread across **124 distinct months** from 2015-12 to 2026-07, with
  only 4 empty months in a 128-month span. Median 6 datasets/month.

Two lumps are visible and are genuine portal history rather than data problems:

| Month | Datasets | Reading |
| --- | ---: | --- |
| 2015-12 | 113 | Portal launch seed load |
| 2017-11 | 91 | Second large onboarding wave |

## What this cannot see

- **Deletions and withdrawals.** `metadata_created` only ever grows. A dataset
  removed from the portal simply stops appearing in future pulls; it does not
  produce a "removed in month X" entry. Catching that needs a diff between two
  `data/catalogue.json` commits — the git history makes it possible, the build
  does not do it yet.
- **Updates to existing datasets.** `metadata_modified` is captured in
  `data/catalogue.json` but is deliberately not used for the month tree; it churns
  on every resource refresh and would swamp the actual additions. A separate
  "recently updated" view would need its own dedupe policy.
- **Private/unpublished datasets**, by definition.
- **Backdated entries.** *Inferred:* nothing observed suggests publishers can set
  `metadata_created` retroactively, but if one ever did, a past month's file would
  change on rebuild. That would show up as a diff in an old month — worth a glance
  rather than an assumption that old months are frozen.

Also worth knowing: `status_show` returns **HTTP 403** on this portal while the
rest of the action API is open, and per-organisation `package_count` comes back
null from `organization_list`, so publisher counts must be computed from search
results. Both were first documented in
[Israel-Open-Data-Resources](https://github.com/danielrosehill/Israel-Open-Data-Resources).

## Folder naming

Months are `months/YYYY-MM/`, not the `MMYY` form used elsewhere in these
projects (`060526` = 6 May 2026). With 124 months spanning 11 years, `MMYY`
does not sort chronologically as a string — `0126` sorts before `1225` — so an
`ls` or a GitHub file listing would scramble the timeline. `YYYY-MM` sorts
correctly everywhere and needs no explanation to a stranger.

## Rebuilding

```bash
./build.sh              # fetch from the API, then rebuild everything
./build.sh --offline    # rebuild from the cached data/catalogue.json
```

The build is idempotent — it rewrites every month from scratch, so a run with no
upstream change produces no diff. That is what makes `git diff` after a build a
meaningful answer to "what did the portal add since last time".

`data/translations.json` is pulled from
[Israel-Open-Data-Catalogue-Translations](https://github.com/danielrosehill/Israel-Open-Data-Catalogue-Translations)
for the English title column. That project has **two shapes** and they are not
equal quality: the root `translations.json` is LLM output
(`google/gemini-2.0-flash-001`, snapshot 2026-05-06) and carries a `model` field,
while the older per-snapshot copies under `060526/` are dictionary-based, carry
`confidence: dictionary`, and produce visible mangling like `"Database הFlights"`.
The build accepts either and records which one in the `translation_source` CSV
column. Use the root file.

Coverage is 1173/1197 (97%). The gap is datasets published after the translation
snapshot — they show `—` in the English column until that repo is refreshed.
