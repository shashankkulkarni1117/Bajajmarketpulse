import json, sys, html
from datetime import date
from email.message import EmailMessage
from email.utils import formatdate
digest_date, dash_url, out_dir, *files = sys.argv[1:]
items = []
for f in files:
    items += json.load(open(f, encoding="utf-8"))
REGIONS = ["Africa", "Latin America", "Asia ex-India", "Europe", "Global logistics"]
RANK = {"High": 0, "Medium": 1, "Low": 2}
COL = {"Negative": ("#c2361f", "#fbe9e5"), "Positive": ("#1c7a46", "#e3f3e9"), "Neutral": ("#5b6578", "#eceef2")}
e = html.escape
d = date.fromisoformat(digest_date)
nice = d.strftime("%a %d %b %Y")
def sort_key(i):
    return (RANK.get(i.get("impact_level"), 3), 0 if i.get("impact") == "Negative" else 1)
def card(i):
    fg, bg = COL.get(i.get("impact"), COL["Neutral"])
    also = ", ".join(i.get("also_reported_by") or [])
    return f"""
<tr><td style="padding:0 0 12px 0">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border:1px solid #dde1e8;border-left:4px solid {fg};border-radius:6px;background:#ffffff">
  <tr><td style="padding:12px 14px;font-family:Segoe UI,Arial,sans-serif">
   <div style="font-size:11px;color:#5b6578;text-transform:uppercase;letter-spacing:.04em">{e(i['category'])} &middot; {e(i['country'])} &middot; {e(i['impact_level'])} impact</div>
   <div style="font-size:16px;font-weight:700;color:#14213a;margin:4px 0 6px"><a href="{e(i['url'])}" style="color:#14213a;text-decoration:none">{e(i['title'])}</a></div>
   <div style="font-size:14px;color:#2b3448;line-height:1.45">{e(i['summary'])}</div>
   <div style="margin-top:8px;padding:8px 10px;background:{bg};border-radius:4px;font-size:13px;color:#14213a;line-height:1.4">{e(i['bajaj_impact'])}</div>
   <div style="font-size:12px;color:#5b6578;margin-top:6px">Source: <a href="{e(i['url'])}" style="color:#1d4fd8">{e(i['source'])}</a>{(' &middot; Also reported by ' + e(also)) if also else ''}</div>
  </td></tr>
 </table>
</td></tr>"""
high = sorted([i for i in items if i.get("impact_level") == "High"], key=sort_key)
neg = sum(1 for i in items if i.get("impact") == "Negative")
pos = sum(1 for i in items if i.get("impact") == "Positive")
top_rows = "".join(f'<li style="margin:0 0 6px;color:{COL.get(i["impact"], COL["Neutral"])[0]}"><span style="color:#2b3448">{e(i["country"])}: {e(i["title"])}</span></li>' for i in high)
sections = ""
for r in REGIONS:
    ri = sorted([i for i in items if i["region"] == r], key=sort_key)
    if not ri:
        continue
    sections += f'<tr><td style="padding:18px 0 8px;font-family:Arial,sans-serif;font-size:13px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#1d4fd8;border-bottom:2px solid #1d4fd8">{e(r)} &middot; {len(ri)} stories</td></tr><tr><td style="height:10px"></td></tr>'
    sections += "".join(card(i) for i in ri)
body = f"""<!doctype html><html><body style="margin:0;background:#f5f6f8">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f5f6f8"><tr><td align="center" style="padding:20px 12px">
<table role="presentation" width="640" cellpadding="0" cellspacing="0" style="max-width:640px;width:100%">
<tr><td style="background:#14213a;color:#ffffff;padding:18px 20px;border-radius:8px 8px 0 0;font-family:Arial,sans-serif">
 <div style="font-size:22px;font-weight:800">Bajaj Market Pulse</div>
 <div style="font-size:13px;color:#c9d3e6;margin-top:2px">Daily export-market digest &middot; {nice} &middot; news from the previous day</div>
</td></tr>
<tr><td style="background:#ffffff;padding:16px 20px;font-family:Segoe UI,Arial,sans-serif;border:1px solid #dde1e8;border-top:0">
 <div style="font-size:14px;color:#14213a"><b>{len(items)}</b> new stories &middot; <b>{len(high)}</b> high impact &middot; <span style="color:#c2361f"><b>{neg}</b> negative</span> &middot; <span style="color:#1c7a46"><b>{pos}</b> positive</span></div>
 <div style="font-size:13px;font-weight:700;margin:14px 0 6px;color:#14213a">Top items to watch</div>
 <ul style="margin:0;padding-left:18px;font-size:13px;color:#2b3448;line-height:1.45">{top_rows}</ul>
 <div style="margin-top:14px"><a href="{e(dash_url)}" style="display:inline-block;background:#1d4fd8;color:#ffffff;padding:9px 16px;border-radius:6px;font-size:14px;font-weight:600;text-decoration:none">Open dashboard and archive</a></div>
</td></tr>
<tr><td style="padding:0 2px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{sections}</table>
</td></tr>
<tr><td style="font-family:Arial,sans-serif;font-size:11px;color:#5b6578;padding:14px 4px;line-height:1.5">Stories are de-duplicated against earlier digests, so each event appears once. Box colour shows the likely effect on Indian two-wheeler exporters (green positive, red negative, grey neutral); for competitor model launches it shows the effect on Bajaj. Impact lines are analyst estimates, not company guidance. Click a headline to read the original article.</td></tr>
</table></td></tr></table></body></html>"""
open(f"{out_dir}/digest-{digest_date}.html", "w", encoding="utf-8").write(body)
msg = EmailMessage()
msg["Subject"] = f"Bajaj Market Pulse | {nice} | {len(high)} high-impact items"
msg["Date"] = formatdate(localtime=True)
msg["X-Unsent"] = "1"
msg.set_content(f"Bajaj Market Pulse {nice}. Open in an HTML-capable mail client. Dashboard: {dash_url}")
msg.add_alternative(body, subtype="html")
open(f"{out_dir}/Bajaj-Market-Pulse-{digest_date}.eml", "wb").write(bytes(msg))
print(f"{len(items)} items, {len(high)} high impact")
