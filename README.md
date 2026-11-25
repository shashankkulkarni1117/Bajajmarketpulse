# Bajaj Market Pulse – website kit (GitHub + Netlify)

A free, static website for the daily Bajaj export-market digest:

- **Dashboard** (`index.html`): opens on **Latest** (today's and yesterday's editions, grouped country by country, NewsNow-style). Everything older is under **Archive**, with a **month** filter and an edition picker. Category buttons include **New Model Launch**; there is also a country browser by region, effect / impact filters, search and update history on each story. The page design lives in `scripts/index_template.html`.
- **Daily editions** (`digest/YYYY-MM-DD.html` and `digest/latest.html`): the email-style digest for each morning.
- **Archive data** (`news.json`): already seeded with all 316 stories from 3 to 16 Nov 2026.

It costs nothing to run. GitHub's free plan stores it, Netlify's free plan hosts it, and the research is still done by your
**Claude scheduled task**, which is part of your Claude plan. There's no API key and no extra token spend.

```
06:00 IST  Claude scheduled task runs (research -> dedupe -> email draft -> dashboard)
           └─ STEP 5: commits inbox/<today>.json + rebuilt site to GitHub
~06:45     Netlify sees the push and redeploys (about 1 minute)
07:30      GitHub "watchdog" checks today's edition exists; if not, GitHub emails you
```

## Folder layout

| Path | What it is |
|---|---|
| `data/news.json` | The archive, with one record per news event (deduped by `topic_key`) |
| `inbox/YYYY-MM-DD.json` | What each morning's run found (new stories + updates) |
| `scripts/add_day.py` | Merges an inbox file into the archive. Enforces published = yesterday, dedupes by URL/key, and gives the same result if run twice |
| `scripts/build_site.py` | Builds `public/` (dashboard + edition pages). Plain Python, no packages |
| `scripts/build_email.py` | Optional: builds the Outlook `.eml` draft from an items file |
| `public/` | The built site that Netlify serves (committed, so it works even without a build) |
| `netlify.toml` | Netlify settings (build command + publish folder) |
| `.github/workflows/check.yml` | Validates the data and builds the site on every push |
| `.github/workflows/watchdog.yml` | Daily 07:30 IST check that the morning edition arrived |
| `ROUTINE_STEP5.md` | The step to add to your Claude scheduled task |

## Setup (about 15 minutes, one time)

### 1. Put the kit on GitHub
1. Sign in at github.com and create a **new repository** named `bajaj-market-pulse`. Make it **Private** (Netlify can still deploy it), with no README.
2. Unzip this kit and upload everything:
   - **Website:** on the empty repo page click *uploading an existing file*, drag in **the contents** of the unzipped folder, then click *Commit changes*.
     The `.github` folder is hidden on Mac/Windows, so show hidden files (Mac: Cmd+Shift+.) or create the two workflow files by hand from the zip.
   - **Command line:**
     ```bash
     cd bajaj-market-pulse-kit
     git init -b main && git add -A && git commit -m "Initial kit"
     git remote add origin https://github.com/<you>/bajaj-market-pulse.git
     git push -u origin main
     ```

### 2. Connect Netlify
1. Sign in at app.netlify.com (you can use your GitHub account) and choose **Add new site → Import an existing project → GitHub**.
2. Pick `bajaj-market-pulse`. Netlify reads `netlify.toml`, so leave the build settings as they are and click **Deploy**.
3. Under **Site configuration → Change site name**, set something like `bajaj-market-pulse` → `https://bajaj-market-pulse.netlify.app`.
4. Optional, to keep it private: on the free plan the URL isn't listed anywhere and has `noindex` set, but anyone with the link can open it.
   For a password, Netlify's paid tier has *Password protection*. Another option is to put the site behind Cloudflare Access (free for up to 50 users).

### 3. Give the Claude task permission to push
Create a **fine-grained personal access token** on GitHub: *Settings → Developer settings → Fine-grained tokens → Generate*.
- Repository access: **Only select repositories → bajaj-market-pulse**
- Permissions: **Contents: Read and write** (nothing else)
- Expiry: up to 1 year (set a reminder to renew it)

### 4. Add Step 5 to the scheduled task
Open `ROUTINE_STEP5.md`, fill in your GitHub user, token and Netlify URL, and paste the block at the end of the
"Bajaj Market Pulse daily digest" scheduled task prompt in Claude. Or just tell Claude in a chat:
*"Add the website step to my Bajaj Market Pulse task – repo `<you>/bajaj-market-pulse`, site `<netlify url>`, token `<token>`."*
The token is stored in your task's prompt, which only your account can see. Because it's limited to this one repo, the risk is small.

### 5. Schedule
The scheduled task runs daily at **06:00 IST** (retries at 07:00 and 08:00), so the site shows yesterday's news by about 07:00.
If you change the task's time, move the watchdog in `.github/workflows/watchdog.yml` too, to about an hour after the task.

### 6. Turn on the watchdog email
GitHub → your avatar → **Settings → Notifications → Actions**: tick *Send notifications for failed workflows only*.
If a morning edition is missing, you'll get an email at about 07:30 IST.

## Running it by hand
```bash
python3 scripts/add_day.py inbox/2026-11-17.json   # merge a day
python3 scripts/build_site.py                      # rebuild public/
open public/index.html                             # preview locally (no server needed)
```

## Notes
- **Dedupe rules** in `add_day.py`: a story whose URL is already stored is skipped. A reused `topic_key` for a different event gets
  `-<date>` appended. Updates append to the story's `updates` list and add the publisher to `also_reported_by`.
- **Quiet days**: the task still commits an empty inbox file, so the watchdog stays green.
- **Claude dashboard**: the Claude artifact dashboard keeps working as before. The website is a public-facing mirror built from the same data.
