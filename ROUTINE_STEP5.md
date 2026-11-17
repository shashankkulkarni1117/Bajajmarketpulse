# Step 5 to add to the Claude scheduled task

Paste the block below at the **end** of the "Bajaj Market Pulse daily digest" scheduled task prompt
(or ask Claude: "add the website step to my Bajaj Market Pulse task" and give it your repo name and Netlify link).
Replace the three `<...>` placeholders first.

---

STEP 5 - Publish the website (GitHub + Netlify):
1. Write `inbox/<DIGEST_DATE>.json` as `{"digest_date": DIGEST_DATE, "new": [the new items from STEP 3, all fields except found_via], "updates": [one entry per stored story you updated in STEP 3: {"topic_key", "source", "url", "note", "also_reported_by": []}]}`. Write this file EVERY day, even when both lists are empty (the website's watchdog checks for it).
2. Run in Bash:
```
git clone --depth 1 https://x-access-token:<GITHUB_TOKEN>@github.com/<GITHUB_USER>/bajaj-market-pulse.git /tmp/site
cp inbox/<DIGEST_DATE>.json /tmp/site/inbox/
cd /tmp/site && python3 scripts/add_day.py inbox/<DIGEST_DATE>.json && python3 scripts/build_site.py
git -c user.name="Bajaj Market Pulse bot" -c user.email="bot@users.noreply.github.com" add -A
git -c user.name="Bajaj Market Pulse bot" -c user.email="bot@users.noreply.github.com" commit -m "Digest <DIGEST_DATE>" && git push origin main
```
3. Netlify deploys automatically within about a minute. Add the line "Website: <NETLIFY_URL>" to the SendUserMessage summary. If the clone or push fails, say so in the message and push notification (the dashboard and email draft are still produced), and never print the token.

---

If your GitHub repository is connected to the scheduled task's environment (so `git clone https://github.com/<GITHUB_USER>/bajaj-market-pulse.git` works without a token), drop the `x-access-token:<GITHUB_TOKEN>@` part.
