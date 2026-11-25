# Running Bajaj Market Pulse from a Claude account

Everything the daily digest needs is in this GitHub repository:

| File | What it is |
|---|---|
| `setup/daily-digest-task.md` | The full instructions for the daily scheduled task |
| `data/news.json` | The archive of every story (also used to avoid repeats) |
| `data/markets.json` | Market-size figures and country-name aliases |
| `data/news_page.json` | News tab settings: regions, country order, dispatch markets and presets |
| `inbox/<date>.json` | One file per daily edition |
| `scripts/` | Merge, website build and email-draft scripts |
| `pages/` | The Competition Model Launch, Macroeconomic Outlook and Country Outlook tabs (static pages; replace a file to update its tab) |

The Claude account needs no files and no dashboard. It only needs GitHub access.

## Steps in the Claude account

1. **Connect GitHub.** In claude.ai go to Settings → Connectors → GitHub. Sign in with a GitHub user that has write access to `shashankkulkarni1117/bajajmarketpulse`, and make sure the Claude GitHub App is allowed to access that repository.
2. **Open a new chat and paste the setup message below.**
3. **Check the result.** Claude should confirm one scheduled task named "Bajaj Market Pulse daily digest" that runs at 06:00, 07:00 and 08:00 IST.
4. **Turn off the old tasks.** If the digest was running from another Claude account, pause that account's "Bajaj Market Pulse daily digest" and "Bajaj Market Pulse website check" tasks, so only one account publishes.

## Setup message to paste

```
Please set up my Bajaj Market Pulse daily digest as a scheduled task.

1. Attach the GitHub repository shashankkulkarni1117/bajajmarketpulse (push access) and clone it.
2. Read setup/daily-digest-task.md from the repository. Its full text, unchanged, is the scheduled task's prompt.
3. Create ONE scheduled task:
   - name: Bajaj Market Pulse daily digest
   - schedule: CRON_TZ=Asia/Kolkata 0 6,7,8 * * *   (06:00, 07:00 and 08:00 IST; only the first run each day does the work, the later ones are automatic retries)
   - prompt: the full text of setup/daily-digest-task.md
   - notifications: push and email on
   - runs in the cloud; it does not need my computer
4. Tell me the task's approval setting. If its runs will ask for approval, tell me how to switch it to automatic approval.
5. Do not run the task now and do not change anything in the repository.
```

## How a day works

- At 06:00 IST the task opens the repository. If today's `inbox/<date>.json` already exists, it stops without doing anything.
- Otherwise it researches yesterday's news, drops anything already in `data/news.json`, writes today's inbox file, rebuilds the site and pushes to GitHub. Netlify then updates https://bajajmarketpulse.netlify.app within about a minute.
- It then sends an Outlook-ready email draft (.eml) and a summary message.
- If anything failed, the 07:00 and 08:00 runs do the whole job again.
- The GitHub watchdog (`.github/workflows/watchdog.yml`, 07:30 IST) emails the repository owner if no edition exists by then.
