#!/usr/bin/env python3
"""Merge one day's research into data/news.json.

Usage:  python3 scripts/add_day.py inbox/2026-11-17.json

Inbox file format:
{
  "digest_date": "2026-11-17",
  "new": [ {title, summary, region, country, category, source, url, published,
            impact, impact_level, bajaj_impact, topic_key, also_reported_by}, ... ],
  "updates": [ {"topic_key": "...", "source": "...", "url": "...", "note": "...",
                "also_reported_by": ["optional extra publisher"]}, ... ]
}
Rules enforced: published must equal digest_date - 1 day; topic_key collisions get
"-<digest_date>" appended; running the same inbox twice changes nothing.
"""
import json, os, sys
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "news.json")
REQ = ["title", "summary", "region", "country", "category", "source", "url", "published",
       "impact", "impact_level", "bajaj_impact", "topic_key"]
REGIONS = {"Africa", "Latin America", "Asia ex-India", "Europe", "Global logistics"}
CATS = {"Economy", "Disasters", "Currency", "Banking", "Loan Rates", "Import Duty",
        "EV Expansion", "New Model", "Two-Wheeler Sales", "Competitors",
        "Logistics", "Politics", "Travel & Tourism", "Transport & Infrastructure", "Aggregator Tie-ups",
        "Commodities"}


def main(path):
    inbox = json.load(open(path, encoding="utf-8"))
    dd = inbox["digest_date"]
    target = (date.fromisoformat(dd) - timedelta(days=1)).isoformat()
    news = json.load(open(DATA, encoding="utf-8"))
    by_key = {n["topic_key"]: n for n in news}
    urls = {n["url"] for n in news}
    added = skipped = updated = 0

    for it in inbox.get("new", []):
        miss = [k for k in REQ if not it.get(k)]
        if miss or it["published"] != target or it["region"] not in REGIONS or it["category"] not in CATS:
            print(f"SKIP (invalid: {miss or it.get('published')} {it.get('region')} {it.get('category')}): {it.get('title')}")
            skipped += 1
            continue
        if it["url"] in urls:
            print(f"SKIP (url already stored): {it['title']}")
            skipped += 1
            continue
        it.pop("found_via", None)
        key = it["topic_key"]
        if key in by_key:
            key = f"{key}-{dd}"
            if key in by_key:
                skipped += 1
                continue
            it["topic_key"] = key
        it.setdefault("also_reported_by", [])
        it.update(digest_date=dd, first_seen=dd, updates=[])
        news.append(it)
        by_key[key] = it
        urls.add(it["url"])
        added += 1

    for u in inbox.get("updates", []):
        doc = by_key.get(u.get("topic_key"))
        if not doc:
            print(f"SKIP update (unknown topic_key): {u.get('topic_key')}")
            continue
        changed = False
        if u.get("note") and not any(x.get("url") == u.get("url") for x in doc.get("updates", [])):
            doc.setdefault("updates", []).append({"date": dd, "source": u.get("source", ""), "url": u.get("url", ""), "note": u["note"]})
            doc["last_updated"] = dd
            changed = True
        for pub in [u.get("source")] + list(u.get("also_reported_by") or []):
            if pub and pub != doc.get("source") and pub not in doc.setdefault("also_reported_by", []):
                doc["also_reported_by"].append(pub)
                changed = True
        updated += changed

    news.sort(key=lambda n: (n.get("digest_date", ""), n.get("topic_key", "")), reverse=True)
    json.dump(news, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{dd}: added {added}, updated {updated}, skipped {skipped}; archive now {len(news)} stories")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
