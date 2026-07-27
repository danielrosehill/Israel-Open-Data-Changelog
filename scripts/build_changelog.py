#!/usr/bin/env python3
"""Turn data/catalogue.json into a month-by-month changelog.

Emits, for every month that saw at least one dataset published:

    months/YYYY-MM/README.md    human-readable table
    months/YYYY-MM/datasets.csv machine-readable, same rows

plus the repo README index and additions-by-month.csv across the whole span.

Everything is derived from `metadata_created`, so a rebuild is idempotent: run it
after any fetch and only genuinely-changed months produce a diff.
"""
import calendar
import collections
import csv
import json
import pathlib
import datetime as dt

ROOT = pathlib.Path(__file__).resolve().parent.parent
CATALOGUE = ROOT / "data" / "catalogue.json"
TRANSLATIONS = ROOT / "data" / "translations.json"
MONTHS_DIR = ROOT / "months"
PORTAL = "https://data.gov.il/dataset"

CSV_FIELDS = [
    "created",
    "slug",
    "title_he",
    "title_en_hint",
    "translation_source",
    "org_slug",
    "org_title_he",
    "num_resources",
    "formats",
    "license",
    "url",
]


def load_translations():
    """Slug -> (English title, what produced it), only where translation happened.

    Sourced from Israel-Open-Data-Catalogue-Translations. Note the two shapes in
    that project: the root `translations.json` is LLM output and carries a `model`
    field, while the older per-snapshot copies are dictionary-based and carry
    `confidence: dictionary` (visibly worse — partial word swaps like
    "Database הFlights"). Both are accepted; the provenance rides along in the CSV
    so the difference stays visible.

    Where english_title is byte-identical to the Hebrew, nothing was actually
    translated, so it is dropped rather than presented as English.
    """
    if not TRANSLATIONS.exists():
        return {}
    raw = json.loads(TRANSLATIONS.read_text(encoding="utf-8"))
    out = {}
    for slug, rec in raw.items():
        en, he = (rec.get("english_title") or "").strip(), (rec.get("hebrew_title") or "").strip()
        if en and en != he:
            source = rec.get("model") or rec.get("confidence") or "unknown"
            out[slug] = (en, source)
    return out


def row_for(d, translations):
    slug = d.get("name") or ""
    en, conf = translations.get(slug, ("", ""))
    org = d.get("organization") or {}
    formats = sorted({(r.get("format") or "").upper() for r in d.get("resources", []) if r.get("format")})
    return {
        "created": (d.get("metadata_created") or "")[:10],
        "slug": slug,
        "title_he": (d.get("title") or "").replace("\n", " ").strip(),
        "title_en_hint": en,
        "translation_source": conf,
        "org_slug": org.get("name") or "",
        "org_title_he": (org.get("title") or "").strip(),
        "num_resources": d.get("num_resources") or 0,
        "formats": ";".join(formats),
        "license": (d.get("license_title") or "").strip(),
        "url": f"{PORTAL}/{slug}" if slug else "",
    }


def md_escape(text):
    return (text or "").replace("|", "\\|")


def write_month(month, rows, org_counts):
    """One folder per month: prose + table + the same rows as CSV."""
    folder = MONTHS_DIR / month
    folder.mkdir(parents=True, exist_ok=True)
    year, mon = (int(x) for x in month.split("-"))
    label = f"{calendar.month_name[mon]} {year}"

    lines = [
        f"# data.gov.il — datasets added in {label}",
        "",
        f"**{len(rows)}** dataset{'s' if len(rows) != 1 else ''} first published this month, "
        f"by `metadata_created`.",
        "",
    ]

    top = org_counts.most_common(3)
    if top:
        summary = ", ".join(f"{name} ({n})" for name, n in top)
        lines += [f"Most active publisher{'s' if len(top) > 1 else ''}: {summary}.", ""]

    lines += [
        "| Added | Dataset (Hebrew) | English title (hint) | Publisher | Res. | Formats |",
        "| --- | --- | --- | --- | ---: | --- |",
    ]
    for r in rows:
        lines.append(
            f"| {r['created']} "
            f"| [{md_escape(r['title_he']) or r['slug']}]({r['url']}) "
            f"| {md_escape(r['title_en_hint']) or '—'} "
            f"| {md_escape(r['org_title_he']) or '—'} "
            f"| {r['num_resources']} "
            f"| {md_escape(r['formats']) or '—'} |"
        )
    lines += [
        "",
        "English titles come from "
        "[Israel-Open-Data-Catalogue-Translations](https://github.com/danielrosehill/Israel-Open-Data-Catalogue-Translations)"
        " (LLM-translated, snapshot 2026-05-06). The Hebrew title is authoritative; "
        "datasets published after that snapshot show no English until it is refreshed. "
        "`datasets.csv` records which model produced each one.",
        "",
        f"Machine-readable: [`datasets.csv`](./datasets.csv) · [full index](../../README.md)",
        "",
    ]
    (folder / "README.md").write_text("\n".join(lines), encoding="utf-8")

    with (folder / "datasets.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=CSV_FIELDS)
        w.writeheader()
        w.writerows(rows)


def month_span(first, last):
    """Every YYYY-MM from first to last inclusive, including the empty ones."""
    y, m = (int(x) for x in first.split("-"))
    ly, lm = (int(x) for x in last.split("-"))
    while (y, m) <= (ly, lm):
        yield f"{y:04d}-{m:02d}"
        m += 1
        if m > 12:
            y, m = y + 1, 1


def write_index(by_month, total, generated):
    first, last = min(by_month), max(by_month)
    span = list(month_span(first, last))
    empty = [m for m in span if m not in by_month]
    peak = max(by_month.items(), key=lambda kv: len(kv[1]))

    by_year = collections.defaultdict(int)
    for m, rows in by_month.items():
        by_year[m[:4]] += len(rows)

    lines = [
        "# Israel Open Data Changelog",
        "",
        "What appeared on [data.gov.il](https://data.gov.il), month by month, newest first.",
        "",
        f"**{total} datasets** across **{len(by_month)} months** — {first} to {last}. "
        f"Generated {generated} from the CKAN API.",
        "",
        "The portal publishes a catalogue but no changelog: there is no way to ask it "
        "*what is new since I last looked*. Every dataset does carry a reliable "
        "`metadata_created`, so that history can be reconstructed and then kept current. "
        "This repo is that reconstruction.",
        "",
        "- One folder per month: `months/YYYY-MM/` with a `README.md` table and a `datasets.csv`.",
        "- Rebuild with [`./build.sh`](./build.sh) — idempotent, so only real changes show as a diff.",
        "- Method, API quirks and caveats: [`docs/method.md`](./docs/method.md).",
        "",
        "## Timeline",
        "",
        "| Year | Added | |",
        "| --- | ---: | --- |",
    ]
    scale = max(by_year.values())
    for year in sorted(by_year, reverse=True):
        n = by_year[year]
        bar = "█" * max(1, round(n * 40 / scale))
        lines.append(f"| [{year}](#{year}) | {n} | {bar} |")

    lines += [
        "",
        f"Peak month is **{peak[0]}** with {len(peak[1])} datasets — the portal's initial "
        "seed load rather than a burst of publishing. "
        f"{len(empty)} month{'s' if len(empty) != 1 else ''} in the span saw no additions"
        + (f" ({', '.join(empty)})." if empty else "."),
        "",
        "Whole-timeline aggregate: [`additions-by-month.csv`](./additions-by-month.csv).",
        "",
        "## Months",
        "",
    ]

    for year in sorted(by_year, reverse=True):
        lines += [f"### {year}", "", "| Month | Added | Publishers | Index |", "| --- | ---: | ---: | --- |"]
        for m in sorted((m for m in by_month if m.startswith(year)), reverse=True):
            rows = by_month[m]
            orgs = len({r["org_slug"] for r in rows})
            name = calendar.month_name[int(m[5:7])]
            lines.append(
                f"| {name} | {len(rows)} | {orgs} | "
                f"[`{m}/`](./months/{m}/) · [csv](./months/{m}/datasets.csv) |"
            )
        lines.append("")

    lines += [
        "## Related",
        "",
        "| Repo | What it holds |",
        "| --- | --- |",
        "| [Israel-Open-Data-Resources](https://github.com/danielrosehill/Israel-Open-Data-Resources) | "
        "Catalogue snapshots, the CKAN API documentation, bilingual PDF catalogue, index of Israeli open-data projects |",
        "| [Israel-Open-Data-Catalogue-Translations](https://github.com/danielrosehill/Israel-Open-Data-Catalogue-Translations) | "
        "Hebrew→English mapping keyed by dataset slug (source of the English hints here) |",
        "",
    ]
    (ROOT / "README.md").write_text("\n".join(lines), encoding="utf-8")

    with (ROOT / "additions-by-month.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["month", "datasets_added", "distinct_publishers"])
        for m in span:
            rows = by_month.get(m, [])
            w.writerow([m, len(rows), len({r["org_slug"] for r in rows})])


def main():
    records = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    translations = load_translations()

    by_month = collections.defaultdict(list)
    undated = 0
    for d in records:
        created = d.get("metadata_created")
        if not created:
            undated += 1
            continue
        by_month[created[:7]].append(row_for(d, translations))

    if undated:
        print(f"WARNING: {undated} datasets have no metadata_created and were skipped")

    # Stale month folders would otherwise linger if a dataset were withdrawn.
    for existing in MONTHS_DIR.glob("[0-9][0-9][0-9][0-9]-[0-9][0-9]"):
        if existing.name not in by_month:
            for f in existing.iterdir():
                f.unlink()
            existing.rmdir()
            print(f"removed now-empty month {existing.name}")

    for month, rows in by_month.items():
        rows.sort(key=lambda r: (r["created"], r["slug"]), reverse=True)
        orgs = collections.Counter(r["org_title_he"] or r["org_slug"] for r in rows)
        write_month(month, rows, orgs)

    generated = dt.date.today().isoformat()
    write_index(by_month, sum(len(v) for v in by_month.values()), generated)
    print(f"built {len(by_month)} months, {sum(len(v) for v in by_month.values())} datasets")


if __name__ == "__main__":
    main()
