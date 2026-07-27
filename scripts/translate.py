#!/usr/bin/env python3
"""Fill in English titles and descriptions for every dataset in the catalogue.

data.gov.il publishes no English metadata at all — there is no `title_translated`
field and nothing translation-shaped in `extras` (checked across all 1197 packages,
2026-07-27). A handful of publishers write their title in Latin script themselves;
everything else is Hebrew only. So English here is machine translation, and the
build labels it as such rather than presenting it as official.

Idempotent and incremental: a dataset is only sent to the model when it has no
cached English yet, or when its Hebrew title/description has changed since it was
last translated (tracked by source hash). Steady-state cost is a handful of
datasets per month.

Needs one of OPENAI_API_KEY or OPENROUTER_API_KEY in the environment — whichever
is present decides the provider, OpenAI first. Run inside the repo venv:

    .venv/bin/python scripts/translate.py

Override the model with OR_MODEL / OPENAI_MODEL if the default is unavailable.
"""
import hashlib
import json
import os
import pathlib
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from openai import OpenAI

ROOT = pathlib.Path(__file__).resolve().parent.parent
CATALOGUE = ROOT / "data" / "catalogue.json"
CACHE = ROOT / "data" / "translations.json"

BATCH = 12
WORKERS = 8


def provider():
    """(client, model_name). OpenAI wins when both keys are present.

    The sibling translations repo used OpenRouter + gemini-2.0-flash; both paths are
    kept so cached entries from either remain explicable by their `model` field.
    """
    referer = {
        "HTTP-Referer": "https://github.com/danielrosehill/Israel-Open-Data-Changelog",
        "X-Title": "Israel Open Data Changelog",
    }
    if os.getenv("OPENAI_API_KEY"):
        model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
        return OpenAI(api_key=os.environ["OPENAI_API_KEY"]), model
    key = os.getenv("OPENROUTER_API_KEY") or os.getenv("OR_API_KEY")
    if key:
        model = os.getenv("OR_MODEL", "google/gemini-2.0-flash-001")
        return OpenAI(base_url="https://openrouter.ai/api/v1", api_key=key, default_headers=referer), model
    sys.exit("ERROR: set OPENAI_API_KEY or OPENROUTER_API_KEY")


HEBREW = re.compile(r"[֐-׿]")

SYSTEM = (
    "You translate Hebrew government dataset metadata into clear, professional English. "
    "Output only valid JSON. No commentary, no markdown fences. "
    "Translate idiomatically — never leave Hebrew words mixed inside English text. "
    "Preserve technical terms (CKAN, GIS, NIS, GTFS, etc.). Keep translations concise. "
    "If an input title is already in English, return it unchanged."
)


def src_hash(title, notes):
    return hashlib.sha256(((title or "") + "|" + (notes or "")).encode("utf-8")).hexdigest()[:16]


def translate_batch(client, model, items):
    payload = [
        {"slug": i["slug"], "hebrew_title": i["title"], "hebrew_description": (i["notes"] or "")[:1500]}
        for i in items
    ]
    user = (
        "Translate each dataset entry to English. Return ONLY a JSON array (no markdown, no prose), "
        "one object per input, in the same order, with keys: slug, english_title, english_description. "
        "If the description is empty, return english_description as an empty string. "
        "Keep english_description under 400 characters when possible.\n\n"
        f"Input: {json.dumps(payload, ensure_ascii=False)}"
    )
    last_err = None
    for attempt in range(4):
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}],
                temperature=0.1,
                max_tokens=4000,
            )
            choice = resp.choices[0]
            # Observed with gpt-4.1-mini on some batches: finish_reason "tool_calls"
            # and content None, with no tools defined in the request. Retrying the
            # same batch does not help; splitting it does — see the singles pass below.
            if choice.message.content is None:
                raise ValueError(f"empty content (finish_reason={choice.finish_reason})")
            text = choice.message.content.strip()
            if text.startswith("```"):
                text = text.split("```", 2)[1]
                text = text[4:] if text.startswith("json") else text
                text = text.strip()
            parsed = json.loads(text)
            # gemini occasionally wraps the array in an object
            if isinstance(parsed, dict):
                for k in ("results", "translations", "data", "items"):
                    if isinstance(parsed.get(k), list):
                        parsed = parsed[k]
                        break
            if not isinstance(parsed, list):
                raise ValueError(f"expected a JSON array, got {type(parsed).__name__}")
            out = {
                r["slug"]: {
                    "english_title": (r.get("english_title") or "").strip(),
                    "english_description": (r.get("english_description") or "").strip(),
                }
                for r in parsed
                if isinstance(r, dict) and r.get("slug")
            }
            u = resp.usage
            return out, (u.prompt_tokens if u else 0, u.completion_tokens if u else 0)
        except Exception as e:  # noqa: BLE001 — any failure should just retry then skip
            last_err = e
            time.sleep(1.5 * (attempt + 1))
    print(f"  batch of {len(items)} failed after retries: {last_err}", file=sys.stderr)
    return {}, (0, 0)


def main():
    records = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    cache = {}
    if CACHE.exists():
        try:
            cache = json.loads(CACHE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            print("cache unreadable, starting fresh", file=sys.stderr)

    todo = []
    for d in records:
        slug, title, notes = d.get("name"), d.get("title") or "", d.get("notes") or ""
        if not slug:
            continue
        h = src_hash(title, notes)
        prev = cache.get(slug)
        if prev and prev.get("source_hash") == h and prev.get("english_title"):
            continue
        # Entries inherited from the sibling translations repo have no source_hash;
        # re-stamp rather than re-translate when the Hebrew still matches.
        if prev and prev.get("english_title") and not prev.get("source_hash"):
            if prev.get("hebrew_title") == title:
                prev["source_hash"] = h
                prev.setdefault("model", "google/gemini-2.0-flash-001")
                prev.setdefault("inherited_from", "Israel-Open-Data-Catalogue-Translations")
                continue
        todo.append({"slug": slug, "title": title, "notes": notes, "hash": h})

    client, model = provider()
    print(f"model: {model}\ncached: {len(cache)}   to translate: {len(todo)}")
    if not todo:
        CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        print("nothing to do")
        return

    def record(item, r):
        cache[item["slug"]] = {
            "hebrew_title": item["title"],
            "hebrew_notes": item["notes"],
            "english_title": r["english_title"],
            "english_description": r["english_description"],
            "source_hash": item["hash"],
            "model": model,
            # Latin-script titles come from the publisher; flag them so the build can
            # say "as published" instead of crediting the model.
            "source_was_latin": not HEBREW.search(item["title"]),
            "translated_at": time.strftime("%Y-%m-%d"),
        }

    def save():
        CACHE.write_text(
            json.dumps(cache, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8"
        )

    def run(chunks, label):
        nonlocal total_in, total_out
        done = 0
        with ThreadPoolExecutor(max_workers=WORKERS) as ex:
            futures = {ex.submit(translate_batch, client, model, c): c for c in chunks}
            for fut in as_completed(futures):
                chunk = futures[fut]
                result, (tin, tout) = fut.result()
                total_in += tin
                total_out += tout
                for item in chunk:
                    r = result.get(item["slug"])
                    if r and r["english_title"]:
                        record(item, r)
                done += 1
                if done % 5 == 0 or done == len(chunks):
                    print(f"  {label} {done}/{len(chunks)} | tokens in={total_in} out={total_out}")
                    save()

    total_in = total_out = 0
    run([todo[i : i + BATCH] for i in range(0, len(todo), BATCH)], "batches")

    def outstanding():
        """Anything still lacking English, or whose English predates a Hebrew edit.

        Both count as unfinished: a stale hash means the cached English describes an
        older version of the dataset, which is the quieter and more misleading failure.
        """
        out = []
        for i in todo:
            c = cache.get(i["slug"])
            if not c or not c.get("english_title") or c.get("source_hash") != i["hash"]:
                out.append(i)
        return out

    # A whole batch can fail on one awkward record, so retry the stragglers alone
    # rather than losing the other eleven with them.
    missing = outstanding()
    if missing:
        print(f"retrying {len(missing)} individually")
        run([[i] for i in missing], "singles")

    save()
    still = [i["slug"] for i in outstanding()]
    print(f"done. {len(cache)} cached. tokens in={total_in} out={total_out} (model: {model})")
    if still:
        print(f"WARNING: {len(still)} untranslated: {', '.join(still[:10])}")


if __name__ == "__main__":
    main()
