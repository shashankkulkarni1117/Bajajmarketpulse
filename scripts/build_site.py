#!/usr/bin/env python3
"""Build the static Bajaj Market Pulse site from data/news.json.

Outputs (all in public/):
  index.html               dashboard + searchable archive (data embedded, works offline too)
  digest/<date>.html       one email-style page per digest date
  news.json                raw data (for anyone who wants to reuse it)
No third-party packages needed - plain Python 3.8+.
"""
import json, html, os, shutil
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "news.json")
OUT = os.path.join(ROOT, "public")
REGIONS = ["Africa", "Latin America", "Asia ex-India", "Europe"]
RANK = {"High": 0, "Medium": 1, "Low": 2}
COL = {"Negative": ("#c2361f", "#fbe9e5"), "Positive": ("#1c7a46", "#e3f3e9"), "Neutral": ("#5b6578", "#eceef2")}
e = html.escape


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
   <div style="font-size:11px;color:#5b6578;text-transform:uppercase;letter-spacing:.04em">{e(i['category'])} &middot; {e(i['country'])} &middot; {e(i['impact_level'])} impact</div>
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
<title>Bajaj Market Pulse - {nice(d)}</title></head><body style="margin:0;background:#f5f6f8">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f5f6f8"><tr><td align="center" style="padding:20px 12px">
<table role="presentation" width="640" cellpadding="0" cellspacing="0" style="max-width:640px;width:100%">
<tr><td style="background:#14213a;color:#ffffff;padding:18px 20px;border-radius:8px 8px 0 0;font-family:Arial,sans-serif">
 <div style="font-size:22px;font-weight:800">Bajaj Market Pulse</div>
 <div style="font-size:13px;color:#c9d3e6;margin-top:2px">Daily export-market digest &middot; {nice(d)} &middot; news from the previous day</div>
 <div style="font-size:12px;margin-top:8px">{nav}</div>
</td></tr>
<tr><td style="background:#ffffff;padding:16px 20px;font-family:Segoe UI,Arial,sans-serif;border:1px solid #dde1e8;border-top:0">
 <div style="font-size:14px;color:#14213a"><b>{len(items)}</b> new stories &middot; <b>{len(high)}</b> high impact &middot; <span style="color:#c2361f"><b>{neg}</b> negative</span> &middot; <span style="color:#1c7a46"><b>{pos}</b> positive</span></div>
 <div style="font-size:13px;font-weight:700;margin:14px 0 6px;color:#14213a">Top items to watch</div>
 <ul style="margin:0;padding-left:18px;font-size:13px;color:#2b3448;line-height:1.45">{top}</ul>
</td></tr>
<tr><td style="padding:0 2px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">{sections}</table></td></tr>
<tr><td style="font-family:Arial,sans-serif;font-size:11px;color:#5b6578;padding:14px 4px;line-height:1.5">Stories are de-duplicated against earlier digests, so each event appears once. Box colour shows the likely effect on Bajaj (green positive, red negative, grey neutral); impact lines are analyst estimates, not company guidance.</td></tr>
</table></td></tr></table></body></html>"""


INDEX = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bajaj Market Pulse</title>
<style>
:root{--bg:#f5f6f8;--card:#fff;--ink:#14213a;--ink2:#2b3448;--mute:#5b6578;--line:#dde1e8;--acc:#1d4fd8;--neg:#c2361f;--negbg:#fbe9e5;--pos:#1c7a46;--posbg:#e3f3e9;--neu:#5b6578;--neubg:#eceef2;--head:#14213a}
@media (prefers-color-scheme:dark){:root{--bg:#0f1420;--card:#171e2d;--ink:#e8ecf4;--ink2:#c5ccda;--mute:#8d97aa;--line:#2a3346;--acc:#7aa2ff;--neg:#ff8a73;--negbg:#3a1f1a;--pos:#6fd39b;--posbg:#16301f;--neu:#a3acbd;--neubg:#232b3b;--head:#0a0f19}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 "Segoe UI",system-ui,Arial,sans-serif}
header{background:var(--head);color:#fff;padding:18px 16px}header .w{max-width:1100px;margin:auto}
h1{margin:0;font-size:22px}header p{margin:2px 0 0;color:#c9d3e6;font-size:13px}
main{max-width:1100px;margin:auto;padding:16px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-bottom:14px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px}.kpi b{display:block;font-size:22px}.kpi span{font-size:12px;color:var(--mute)}
.bar{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 14px}.bar select,.bar input{background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:7px 9px;font:inherit;font-size:14px;min-width:0}
.bar input{flex:1 1 220px}
.card{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--neu);border-radius:8px;padding:12px 14px;margin-bottom:10px}
.card.Negative{border-left-color:var(--neg)}.card.Positive{border-left-color:var(--pos)}
.meta{font-size:11px;color:var(--mute);text-transform:uppercase;letter-spacing:.04em}
.card h3{margin:4px 0 6px;font-size:16px}.card h3 a{color:var(--ink);text-decoration:none}.card h3 a:hover{text-decoration:underline}
.sum{color:var(--ink2);font-size:14px}.imp{margin-top:8px;padding:8px 10px;border-radius:5px;font-size:13px;background:var(--neubg)}
.Negative .imp{background:var(--negbg)}.Positive .imp{background:var(--posbg)}
.src{font-size:12px;color:var(--mute);margin-top:6px}.src a,.up a{color:var(--acc)}.up{font-size:12px;color:var(--ink2);margin-top:4px}
.digests{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0 14px}.digests a{font-size:12px;color:var(--acc);border:1px solid var(--line);background:var(--card);border-radius:14px;padding:3px 9px;text-decoration:none}
.count{font-size:13px;color:var(--mute);margin-bottom:8px}footer{font-size:11px;color:var(--mute);padding:16px;text-align:center}
</style></head><body>
<header><div class="w"><h1>Bajaj Market Pulse</h1><p>Daily export-market digest for Africa, Latin America, Asia ex-India and Europe &middot; updated every morning around 6:00 IST with the previous day's news</p></div></header>
<main>
<div class="kpis" id="kpis"></div>
<div style="font-size:13px;font-weight:700;margin-bottom:4px">Daily editions</div>
<div class="digests" id="digests"></div>
<div class="bar">
 <select id="fDate"></select><select id="fRegion"></select><select id="fCat"></select><select id="fImpact"></select><select id="fLevel"></select>
 <input id="fText" type="search" placeholder="Search country, brand, topic...">
</div>
<div class="count" id="count"></div>
<div id="list"></div>
</main>
<footer>Impact lines are analyst estimates, not company guidance. Built __BUILT__.</footer>
<script id="data" type="application/json">__DATA__</script>
<script>
const D=JSON.parse(document.getElementById('data').textContent);
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const uniq=(k)=>[...new Set(D.map(x=>x[k]).filter(Boolean))].sort();
const dates=uniq('digest_date').reverse();
function opts(el,label,vals){el.innerHTML=`<option value="">${label}</option>`+vals.map(v=>`<option>${esc(v)}</option>`).join('')}
opts($('fDate'),'All editions',dates);opts($('fRegion'),'All regions',["Africa","Latin America","Asia ex-India","Europe"]);
opts($('fCat'),'All categories',uniq('category'));opts($('fImpact'),'Any effect',["Negative","Positive","Neutral"]);opts($('fLevel'),'Any impact level',["High","Medium","Low"]);
$('digests').innerHTML=dates.slice(0,30).map(d=>`<a href="digest/${d}.html">${d}</a>`).join('');
const latest=dates[0];const L=D.filter(x=>x.digest_date===latest);
const k=(n,t)=>`<div class="kpi"><b>${n}</b><span>${t}</span></div>`;
$('kpis').innerHTML=k(latest||'-','Latest edition')+k(L.length,'New stories')+k(L.filter(x=>x.impact_level==='High').length,'High impact')+k(L.filter(x=>x.impact==='Negative').length,'Negative')+k(L.filter(x=>x.impact==='Positive').length,'Positive')+k(D.length,'Stories in archive');
const R={High:0,Medium:1,Low:2};
function render(){
 const f={d:$('fDate').value,r:$('fRegion').value,c:$('fCat').value,i:$('fImpact').value,l:$('fLevel').value,t:$('fText').value.toLowerCase().trim()};
 let rows=D.filter(x=>(!f.d||x.digest_date===f.d||(x.updates||[]).some(u=>u.date===f.d))&&(!f.r||x.region===f.r)&&(!f.c||x.category===f.c)&&(!f.i||x.impact===f.i)&&(!f.l||x.impact_level===f.l)
  &&(!f.t||[x.title,x.summary,x.country,x.source,x.bajaj_impact,x.category].join(' ').toLowerCase().includes(f.t)));
 rows.sort((a,b)=>(b.last_updated||b.digest_date).localeCompare(a.last_updated||a.digest_date)||(R[a.impact_level]-R[b.impact_level]));
 $('count').textContent=rows.length+' stories';
 $('list').innerHTML=rows.slice(0,400).map(x=>`<div class="card ${esc(x.impact)}"><div class="meta">${esc(x.digest_date)} &middot; ${esc(x.region)} &middot; ${esc(x.category)} &middot; ${esc(x.country)} &middot; ${esc(x.impact_level)} impact</div>
 <h3><a href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.title)}</a></h3><div class="sum">${esc(x.summary)}</div><div class="imp">${esc(x.bajaj_impact)}</div>
 <div class="src">Source: <a href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.source)}</a> &middot; published ${esc(x.published)}${(x.also_reported_by||[]).length?' &middot; also '+esc(x.also_reported_by.join(', ')):''}</div>
 ${(x.updates||[]).map(u=>`<div class="up">&#8635; <b>${esc(u.date)}</b>: ${esc(u.note)} (<a href="${esc(u.url)}" target="_blank" rel="noopener">${esc(u.source)}</a>)</div>`).join('')}</div>`).join('');
}
['fDate','fRegion','fCat','fImpact','fLevel','fText'].forEach(id=>$(id).addEventListener('input',render));render();
</script></body></html>"""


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
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(INDEX.replace("__DATA__", data_js).replace("__BUILT__", built))
    json.dump(news, open(os.path.join(OUT, "news.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(f"Built {len(news)} stories, {len(dates)} editions -> public/")


if __name__ == "__main__":
    main()
