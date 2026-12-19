#!/usr/bin/env python3
"""Build the static Bajaj Market Pulse site from data/news.json.

Outputs (all in public/):
  index.html               site shell with four tabs (News, Competition Model Launch, Macroeconomic Outlook,
                           Country Outlook); copied from scripts/shell_template.html
  news.html                News tab: latest edition and archive with filters; built from scripts/news_template.html + data/news_page.json
  <page>.html              the other tabs, copied unchanged from pages/
  digest/<date>.html       one email-style page per digest date
  news.json                raw data (for anyone who wants to reuse it)
No third-party packages needed - plain Python 3.8+.
"""
import re
import json, html, os, shutil
from datetime import date, datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "news.json")
OUT = os.path.join(ROOT, "public")
REGIONS = ["Africa", "Latin America", "Asia ex-India", "Europe", "Global logistics"]
RANK = {"High": 0, "Medium": 1, "Low": 2}
COL = {"Negative": ("#c2361f", "#fbe9e5"), "Positive": ("#1c7a46", "#e3f3e9"), "Neutral": ("#5b6578", "#eceef2")}
e = html.escape


LABELS = {"Two-Wheeler Sales": "Two-Wheeler Sales & Registrations", "New Model": "New Model Launch", "Logistics": "Logistics & Shipping",
          "Economy": "Economy (inflation, GDP)", "Loan Rates": "Interest & Loan Rates", "EV Expansion": "EV & Battery Swapping",
          "Import Duty": "Import Duty & Trade", "Disasters": "Wars, Strikes & Disasters",
          "Commodities": "Commodities (mining, oil, crops)"}
MARKETS = os.path.join(ROOT, "data", "markets.json")


SITE_FONT = '<style>*{font-family:"Segoe UI",system-ui,-apple-system,Roboto,Arial,sans-serif!important}</style>'


def label(c):
    return LABELS.get(c, c)


def sort_key(i):
    return (RANK.get(i.get("impact_level"), 3), 0 if i.get("impact") == "Negative" else 1)


def nice(d):
    return date.fromisoformat(d).strftime("%a %d %b %Y")


def card(i):
    fg, bg = COL.get(i.get("impact"), COL["Neutral"])
    also = ", ".join(i.get("also_reported_by") or [])
    ups = "".join(
        f'<div style="font-size:12px;color:#2b3448;margin-top:4px">&#8635; <b>{e(u.get("date",""))}</b>: {e(u.get("note",""))} '
        f'(<a href="{e(u.get("url",""))}" style="color:#1d4fd8">{e(u.get("source",""))}</a>)</div>'
        for u in (i.get("updates") or []))
    return f"""
<tr><td style="padding:0 0 12px 0">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border:1px solid #dde1e8;border-left:4px solid {fg};border-radius:6px;background:#ffffff">
  <tr><td style="padding:12px 14px;font-family:Segoe UI,Arial,sans-serif">
   <div style="font-size:11px;color:#5b6578;text-transform:uppercase;letter-spacing:.04em">{e(label(i['category']))} &middot; {e(i['country'])} &middot; {e(i['impact_level'])} impact</div>
   <div style="font-size:16px;font-weight:700;color:#14213a;margin:4px 0 6px"><a href="{e(i['url'])}" style="color:#14213a;text-decoration:none">{e(i['title'])}</a></div>
   <div style="font-size:14px;color:#2b3448;line-height:1.45">{e(i['summary'])}</div>
   <div style="margin-top:8px;padding:8px 10px;background:{bg};border-radius:4px;font-size:13px;color:#14213a;line-height:1.4">{e(i['bajaj_impact'])}</div>
   <div style="font-size:12px;color:#5b6578;margin-top:6px">Source: <a href="{e(i['url'])}" style="color:#1d4fd8">{e(i['source'])}</a>{(' &middot; Also reported by ' + e(also)) if also else ''}</div>{ups}
  </td></tr>
 </table>
</td></tr>"""


def digest_page(d, items, updated, prev_d, next_d):
    high = sorted([i for i in items if i.get("impact_level") == "High"], key=sort_key)
    neg = sum(1 for i in items if i.get("impact") == "Negative")
    pos = sum(1 for i in items if i.get("impact") == "Positive")
    top = "".join(f'<li style="margin:0 0 6px">{e(i["country"])}: {e(i["title"])}</li>' for i in high) or "<li>No high-impact items in this edition.</li>"
    sections = ""
    for r in REGIONS:
        ri = sorted([i for i in items if i.get("region") == r], key=sort_key)
        if not ri:
            continue
        sections += (f'<tr><td style="padding:18px 0 8px;font-family:Arial,sans-serif;font-size:13px;font-weight:700;letter-spacing:.06em;'
                     f'text-transform:uppercase;color:#1d4fd8;border-bottom:2px solid #1d4fd8">{e(r)} &middot; {len(ri)} stories</td></tr><tr><td style="height:10px"></td></tr>')
        sections += "".join(card(i) for i in ri)
    if updated:
        sections += ('<tr><td style="padding:18px 0 8px;font-family:Arial,sans-serif;font-size:13px;font-weight:700;letter-spacing:.06em;'
                     'text-transform:uppercase;color:#1d4fd8;border-bottom:2px solid #1d4fd8">Updates to earlier stories</td></tr><tr><td style="height:10px"></td></tr>')
        sections += "".join(card(i) for i in updated)
    nav = '<a href="../index.html" style="color:#c9d3e6">Dashboard</a>'
    if prev_d:
        nav = f'<a href="{prev_d}.html" style="color:#c9d3e6">&larr; {prev_d}</a> &nbsp;|&nbsp; ' + nav
    if next_d:
        nav += f' &nbsp;|&nbsp; <a href="{next_d}.html" style="color:#c9d3e6">{next_d} &rarr;</a>'
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bajaj Global Market Intelligence - {nice(d)}</title></head><body style="margin:0;background:#f5f6f8">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f5f6f8"><tr><td align="center" style="padding:20px 12px">
<table role="presentation" width="640" cellpadding="0" cellspacing="0" style="max-width:640px;width:100%">
<tr><td style="background:#14213a;color:#ffffff;padding:18px 20px;border-radius:8px 8px 0 0;font-family:Arial,sans-serif">
 <div style="font-size:22px;font-weight:800">Bajaj Global Market Intelligence</div>
 <div style="font-size:13px;color:#c9d3e6;margin-top:2px">Daily export-market digest &middot; {nice(d)} &middot; news from the previous day</div>
 <div style="font-size:12px;margin-top:8px">{nav}</div>
</td></tr>
<tr><td style="background:#ffffff;padding:16px 20px;font-family:Segoe UI,Arial,sans-serif;border:1px solid #dde1e8;border-top:0">
 <div style="font-size:14px;color:#14213a"><b>{len(items)}</b> new stories &middot; <b>{len(high)}</b> high impact &middot; <span style="color:#c2361f"><b>{neg}</b> negative</span> &middot; <span style="color:#1c7a46"><b>{pos}</b> positive</span></div>
 <div style="font-size:13px;font-weight:700;margin:14px 0 6px;color:#14213a">Top items to watch</div>
 <ul style="margin:0;padding-left:18px;font-size:13px;color:#2b3448;line-height:1.45">{top}</ul>
</td></tr>
<tr><td style="padding:0 2px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">{sections}</table></td></tr>
<tr><td style="font-family:Arial,sans-serif;font-size:11px;color:#5b6578;padding:14px 4px;line-height:1.5">Stories are de-duplicated against earlier digests, so each event appears once. Box colour shows the likely effect on Indian two-wheeler exporters (green positive, red negative, grey neutral); for competitor model launches it shows the effect on Bajaj. Impact lines are analyst estimates, not company guidance.</td></tr>
</table></td></tr></table></body></html>"""


INDEX = open(os.path.join(ROOT, "scripts", "news_template.html"), encoding="utf-8").read()
PAGE = os.path.join(ROOT, "data", "news_page.json")  # regions, country order, dispatch markets, presets


def main():
    news = json.load(open(DATA, encoding="utf-8"))
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "digest"))
    dates = sorted({n["digest_date"] for n in news if n.get("digest_date")})
    for idx, d in enumerate(dates):
        items = [n for n in news if n.get("digest_date") == d]
        updated = [n for n in news if n.get("digest_date") != d and any(u.get("date") == d for u in (n.get("updates") or []))]
        prev_d = dates[idx - 1] if idx > 0 else None
        next_d = dates[idx + 1] if idx + 1 < len(dates) else None
        open(os.path.join(OUT, "digest", f"{d}.html"), "w", encoding="utf-8").write(digest_page(d, items, updated, prev_d, next_d))
    if dates:
        shutil.copy(os.path.join(OUT, "digest", f"{dates[-1]}.html"), os.path.join(OUT, "digest", "latest.html"))
    data_js = json.dumps(news, ensure_ascii=False).replace("</", "<\\/")
    built = date.today().isoformat()
    markets = json.load(open(MARKETS, encoding="utf-8")) if os.path.exists(MARKETS) else {}
    mk_js = json.dumps(markets, ensure_ascii=False).replace("</", "<\\/")
    ext = json.load(open(PAGE, encoding="utf-8"))
    # "Last updated" always shows the latest edition's date at the fixed 07:00 IST publish time.
    now = datetime.now(timezone(timedelta(hours=5, minutes=30)))
    edition_day = dates[-1] if dates else now.strftime("%Y-%m-%d")
    ext.setdefault("meta", {})["last_updated"] = f"{edition_day}T07:00"
    ext_js = json.dumps(ext, ensure_ascii=False).replace("</", "<\\/")
    open(os.path.join(OUT, "news.html"), "w", encoding="utf-8").write(
        INDEX.replace("__DATA__", data_js).replace("__MARKETS__", mk_js).replace("__EXT__", ext_js))
    shutil.copy(os.path.join(ROOT, "scripts", "shell_template.html"), os.path.join(OUT, "index.html"))
    pages = os.path.join(ROOT, "pages")
    for f in sorted(os.listdir(pages)) if os.path.isdir(pages) else []:
        if f.endswith(".html"):
            # Give every tab the site font from the first paint, so pages that use other fonts
            # (such as Competition Model Launch) do not visibly switch fonts after loading.
            html = open(os.path.join(pages, f), encoding="utf-8").read()
            html = re.sub(r"(<head[^>]*>)", lambda m: m.group(1) + SITE_FONT, html, count=1, flags=re.I)
            open(os.path.join(OUT, f), "w", encoding="utf-8").write(html)
    json.dump(news, open(os.path.join(OUT, "news.json"), "w", encoding="utf-8"), ensure_ascii=False)
    # Files to download from the site (Excel sheets, EIU report PDFs): copied as they are from downloads/
    dl = os.path.join(ROOT, "downloads")
    if os.path.isdir(dl):
        shutil.copytree(dl, os.path.join(OUT, "downloads"), dirs_exist_ok=True)
    print(f"Built {len(news)} stories, {len(dates)} editions -> public/")


if __name__ == "__main__":
    main()
