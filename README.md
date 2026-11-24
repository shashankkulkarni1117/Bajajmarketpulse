# BusinessPulse

Static site hosted on Netlify, deployed from this GitHub repo.

| File | What it is |
|---|---|
| `index.html` | The whole site: News, Competition Model Launch, Macroeconomic Outlook, Country Outlook |
| `news/news.json` | The news stories shown on the News tab |
| `news/markets.json` | Two-wheeler market sizes used to rank countries |
| `news/edition.json` | Edition info (`meta.last_updated`), regions, countries, presets |
| `images/` | Product photos for the Competition Model Launch tab |
| `netlify.toml` | Netlify settings |

## Updating the News tab
Edit or replace the files in `news/` and commit to `main`. Netlify redeploys
automatically and the News tab shows the new stories within a minute.
Change `meta.last_updated` in `edition.json` so the page shows the new edition date.

If the files can't be loaded (for example when `index.html` is opened from disk),
the News tab falls back to the copy built into `index.html`.

## Competition tab images
The Competition Model Launch tab shows product photos from the `images/` folder.
Keep that folder next to `index.html`.
