#!/usr/bin/env python3
"""Turn data/catalogue.json into a month-by-month changelog.

Emits, for every month that saw at least one dataset published:

    months/YYYY-MM/README.md    human-readable table, English and Hebrew
    months/YYYY-MM/datasets.csv machine-readable, same rows plus descriptions

plus the repo README (index + a detail table for the most recent months) and
additions-by-month.csv across the whole span.

Everything is derived from `metadata_created`, so a rebuild is idempotent: run it
after any fetch and only genuinely-changed months produce a diff.
"""
import calendar
import collections
import csv
import json
import pathlib
import re
import datetime as dt

ROOT = pathlib.Path(__file__).resolve().parent.parent
CATALOGUE = ROOT / "data" / "catalogue.json"
TRANSLATIONS = ROOT / "data" / "translations.json"
MONTHS_DIR = ROOT / "months"
PORTAL = "https://data.gov.il/dataset"

# How many recent months get a full detail table on the front page.
RECENT_MONTHS = 3
DESC_CHARS = 200

HEBREW = re.compile(r"[֐-׿]")

CSV_FIELDS = [
    "created",
    "slug",
    "title_he",
    "title_en",
    "title_en_source",
    "description_he",
    "description_en",
    "org_slug",
    "org_title_he",
    "num_resources",
    "formats",
    "license",
    "url",
]


def load_translations():
    """slug -> {english_title, english_description, source}.

    `source` is what the reader needs in order to trust the English: either the
    model that produced it, or "as published" for the handful of datasets whose
    publisher wrote a Latin-script title and where the model returned it unchanged.
    """
    if not TRANSLATIONS.exists():
        return {}
    raw = json.loads(TRANSLATIONS.read_text(encoding="utf-8"))
    out = {}
    for slug, rec in raw.items():
        en = (rec.get("english_title") or "").strip()
        if not en:
            continue
        he = (rec.get("hebrew_title") or "").strip()
        # Derived from the text rather than from translate.py's `source_was_latin`
        # flag, because entries inherited from the sibling repo predate that flag
        # and would otherwise be miscredited to a model that only echoed them.
        if en == he and not HEBREW.search(he):
            source = "as published"
        else:
            source = rec.get("model") or rec.get("confidence") or "unknown"
        out[slug] = {
            "title": en,
            "description": (rec.get("english_description") or "").strip(),
            "source": source,
        }
    return out


def clean(text):
    return re.sub(r"\s+", " ", (text or "")).strip()


def shorten(text, limit=DESC_CHARS):
    text = clean(text)
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0].rstrip(" ,.;:") + "…"


def md_escape(text):
    return clean(text).replace("|", "\\|")


def row_for(d, translations):
    slug = d.get("name") or ""
    tr = translations.get(slug, {})
    org = d.get("organization") or {}
    formats = sorted({(r.get("format") or "").upper() for r in d.get("resources", []) if r.get("format")})
    return {
        "created": (d.get("metadata_created") or "")[:10],
        "slug": slug,
        "title_he": clean(d.get("title")),
        "title_en": tr.get("title", ""),
        "title_en_source": tr.get("source", ""),
        "description_he": clean(d.get("notes")),
        "description_en": tr.get("description", ""),
        "org_slug": org.get("name") or "",
        "org_title_he": clean(org.get("title")),
        "num_resources": d.get("num_resources") or 0,
        "formats": ";".join(formats),
        "license": clean(d.get("license_title")),
        "url": f"{PORTAL}/{slug}" if slug else "",
    }


def dataset_cell(r):
    """English title as the link, Hebrew underneath — both are wanted, English leads."""
    title = md_escape(r["title_en"]) or md_escape(r["title_he"]) or r["slug"]
    cell = f"**[{title}]({r['url']})**"
    he = md_escape(r["title_he"])
    if he and he != title:
        cell += f"<br>{he}"
    return cell


def month_label(month):
    year, mon = (int(x) for x in month.split("-"))
    return f"{calendar.month_name[mon]} {year}"


MACHINE_NOTE = (
    "English titles and descriptions are machine translations "
    "(`gpt-4.1-mini` / `google/gemini-2.0-flash-001`) — data.gov.il publishes no English "
    "metadata. The Hebrew is the authoritative text; `datasets.csv` records which model "
    "produced each row."
)


def write_month(month, rows, org_counts):
    """One folder per month: prose + table + the same rows as CSV."""
    folder = MONTHS_DIR / month
    folder.mkdir(parents=True, exist_ok=True)

    lines = [
        f"# data.gov.il — datasets added in {month_label(month)}",
        "",
        f"**{len(rows)}** dataset{'s' if len(rows) != 1 else ''} first published this month, "
        "by `metadata_created`.",
        "",
    ]

    top = org_counts.most_common(3)
    if top:
        summary = ", ".join(f"{name} ({n})" for name, n in top)
        lines += [f"Most active publisher{'s' if len(top) > 1 else ''}: {summary}.", ""]

    lines += [
        "| Added | Dataset | Publisher | What it contains | Res. | Formats |",
        "| --- | --- | --- | --- | ---: | --- |",
    ]
    for r in rows:
        desc = md_escape(shorten(r["description_en"] or r["description_he"]))
        lines.append(
            f"| {r['created']} | {dataset_cell(r)} | {md_escape(r['org_title_he']) or '—'} "
            f"| {desc or '—'} | {r['num_resources']} | {md_escape(r['formats']) or '—'} |"
        )
    lines += [
        "",
        MACHINE_NOTE,
        "",
        "Machine-readable: [`datasets.csv`](./datasets.csv) · [full index](../../README.md)",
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


def recent_section(by_month):
    """Full detail for the newest few months, so the front page answers 'what's new'."""
    lines = ["## What's new", "", f"The last {RECENT_MONTHS} months in full. Older months are indexed below.", ""]
    for month in sorted(by_month, reverse=True)[:RECENT_MONTHS]:
        rows = by_month[month]
        lines += [
            f"### {month_label(month)}",
            "",
            f"{len(rows)} dataset{'s' if len(rows) != 1 else ''} · [month page](./months/{month}/)",
            "",
            "| Added | Dataset | Publisher | What it contains |",
            "| --- | --- | --- | --- |",
        ]
        for r in rows:
            desc = md_escape(shorten(r["description_en"] or r["description_he"]))
            lines.append(
                f"| {r['created']} | {dataset_cell(r)} | {md_escape(r['org_title_he']) or '—'} | {desc or '—'} |"
            )
        lines.append("")
    return lines


def write_index(by_month, total, generated):
    first, last = min(by_month), max(by_month)
    span = list(month_span(first, last))
    empty = [m for m in span if m not in by_month]
    peak = max(by_month.items(), key=lambda kv: len(kv[1]))

    by_year = collections.Counter()
    for m, rows in by_month.items():
        by_year[m[:4]] += len(rows)

    lines = [
        "# Israel Open Data Changelog",
        "",
        "What appeared on [data.gov.il](https://data.gov.il), month by month, newest first.",
        "",
        f"**{total} datasets** across **{len(by_month)} months** — {first} to {last}. "
        f"Generated {generated}.",
        "",
        "> **Unofficial.** This is not published by, affiliated with or endorsed by "
        "data.gov.il or the Israeli government. It is a third-party view built from the "
        "portal's public CKAN API.",
        "",
        "The portal publishes a catalogue but no changelog: there is no way to ask it "
        "*what is new since I last looked*. Every dataset does carry a `metadata_created` "
        "timestamp, so that history can be reconstructed and then kept current. This repo "
        "is that reconstruction.",
        "",
        "## How it is built, and what that means",
        "",
        "Each dataset is placed in a month by its **`metadata_created`** value, taken "
        "straight from the API — nothing is scraped and no date is inferred. The catalogue "
        "is pulled with `package_search?sort=metadata_created desc`, English is added by "
        "machine translation, and the month tree is regenerated from scratch each run.",
        "",
        "**Treat the dates as indicative, not authoritative.** `metadata_created` is the "
        "record's creation timestamp in the portal's own database. It is the best signal "
        "the API offers and it behaves sensibly here — 124 distinct months, no nulls, "
        "timestamps minutes apart within a publishing session — but it is not a guaranteed "
        "statement of when a dataset became publicly available, and nobody at the portal "
        "warrants it as one. If a date matters, verify it against the dataset page. This is "
        "meant for people trying to keep on top of the catalogue, not for citation.",
        "",
        f"{MACHINE_NOTE[0].upper()}{MACHINE_NOTE[1:]}",
        "",
        "Full method, API quirks and known blind spots: [`docs/method.md`](./docs/method.md).",
        "",
        "- One folder per month: `months/YYYY-MM/` with a `README.md` table and a `datasets.csv`.",
        "- Rebuild with [`./build.sh`](./build.sh) — idempotent, so only real changes show as a diff.",
        "",
    ]

    lines += recent_section(by_month)

    lines += ["## Timeline", "", "| Year | Added | |", "| --- | ---: | --- |"]
    scale = max(by_year.values())
    for year in sorted(by_year, reverse=True):
        n = by_year[year]
        lines.append(f"| [{year}](#{year}) | {n} | {'█' * max(1, round(n * 40 / scale))} |")

    lines += [
        "",
        f"Peak month is **{peak[0]}** with {len(peak[1])} datasets — the portal's initial "
        "seed load rather than a burst of publishing. "
        f"{len(empty)} month{'s' if len(empty) != 1 else ''} in the span saw no additions"
        + (f" ({', '.join(empty)})." if empty else "."),
        "",
        "Whole-timeline aggregate: [`additions-by-month.csv`](./additions-by-month.csv).",
        "",
        "## All months",
        "",
    ]
    for year in sorted(by_year, reverse=True):
        lines += [f"### {year}", "", "| Month | Added | Publishers | Index |", "| --- | ---: | ---: | --- |"]
        for m in sorted((m for m in by_month if m.startswith(year)), reverse=True):
            rows = by_month[m]
            orgs = len({r["org_slug"] for r in rows})
            lines.append(
                f"| {calendar.month_name[int(m[5:7])]} | {len(rows)} | {orgs} | "
                f"[`{m}/`](./months/{m}/) · [csv](./months/{m}/datasets.csv) |"
            )
        lines.append("")

    lines += [
        "## Related",
        "",
        "| Repo | What it holds |",
        "| --- | --- |",
        "| [Israel-Open-Data-Resources](https://github.com/danielrosehill/Israel-Open-Data-Resources) | "
        "Catalogue snapshots, CKAN API documentation, bilingual PDF catalogue, index of Israeli open-data projects |",
        "| [Israel-Open-Data-Catalogue-Translations](https://github.com/danielrosehill/Israel-Open-Data-Catalogue-Translations) | "
        "Hebrew→English mapping keyed by dataset slug; seeded the translations here |",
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

    missing_en = sum(1 for rows in by_month.values() for r in rows if not r["title_en"])
    if missing_en:
        print(f"note: {missing_en} datasets have no English title — run scripts/translate.py")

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

    write_index(by_month, sum(len(v) for v in by_month.values()), dt.date.today().isoformat())
    print(f"built {len(by_month)} months, {sum(len(v) for v in by_month.values())} datasets")


if __name__ == "__main__":
    main()
