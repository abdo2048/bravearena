---
**Title:** https://sheets.works/data-viz/how-many-c...
**Exported:** Monday 12-10-2026, 03:19 AM
**Method:** API capture (DOM questions + live answers)

---

> [!question] Q1
>
> https://sheets.works/data-viz/how-many-cookies
> does using rss for news outlet in my rss reader prevent this cookies?

**Yes, mostly.** When your RSS reader fetches a news outlet's feed, it only requests the XML file — it does **not** render the full webpage, so the tracking scripts, ad pixels, and cookie banners that a browser would encounter are never executed. The majority of RSS feeds work without any cookies at all.

The one caveat: some RSS readers (e.g., RSS Guard) do accept cookies sent by the feed server by default, so the server *can* technically set a cookie on your reader. But this is a tiny fraction of what a browser session accumulates, and most readers let you disable cookie acceptance entirely (e.g., RSS Guard → Network → "Do not accept any incoming cookies").

So RSS is a very effective way to read news while avoiding the bulk of the cookie/tracking footprint the linked data-viz page illustrates.

**Sources**

1. [How to configure RSS Guard to block all cookies - gHacks Tech News](https://www.ghacks.net/2022/09/06/how-to-configure-rss-guard-to-block-all-cookies/)
2. [How to configure RSS Guard to block all cookies - Security & Privacy News - Nsane Forums](https://nsaneforums.com/news/security-privacy-news/how-to-configure-rss-guard-to-block-all-cookies-r8260/)
3. [RSS Feeds + Cookies + Per-Feed CSS: ....How? - DEVONthink - DEVONtechnologies Community](https://discourse.devontechnologies.com/t/rss-feeds-cookies-per-feed-css-how/63793)
4. [r/rss on Reddit: Why is there such variability in the way RSS apps parse thumbnails/favicons/feeds and/or recognize feed addresses?](https://www.reddit.com/r/rss/comments/1ajbqb4/why_is_there_such_variability_in_the_way_rss_apps/)

---

> [!question] Q2
>
> tell me more about cfrss and are there alternative that could be deployed to cloudflare workers or other free tier platforms that doesnt' requires credit card

## CFRSS

**CFRSS** (ituff/cfrss) is a **single-user, self-hosted RSS reader** built with Hono + D1 (Cloudflare's serverless SQLite) that runs entirely on **Cloudflare's free tier** — no credit card, no subscription.

Key features:
- **Four-column desktop reading** with feed tree, card list, and reader pane; collapses to single-column mobile
- **Hourly background refresh** of all feeds (batched to stay under free-tier CPU limits)
- **AI summaries** — one click per article, results cached
- **Full-text translation** — 10 target languages, three display modes (line-by-line, side-by-side, translation only)
- **Read-aloud** — 19 neural voices, paragraph-by-paragraph with highlighting
- **Offline PWA** — install on phone, last 25 articles readable with no network
- **Four themes** — Light, Dark, OLED, E-Ink
- **Article archiving** — full text written to a GitHub repo you own (optional but unlocks full-text reading)
- **OPML import/export**, bookmarks, daily digest, categories & folders
- **Bilingual UI** — English and Chinese

**Deployment:** One-click "Deploy to Cloudflare" button, or manually via `wrangler`. You need only a free Cloudflare account. Optional: a GitHub token (for full-text archiving) and any OpenAI-compatible endpoint (for AI features).

---

## Alternatives on Free-Tier Platforms (No Credit Card)

| Project | What it does | Platform | Notes |
|---|---|---|---|
| RSSFlare | Minimalist RSSHub alternative | Cloudflare Workers | Fully free, zero maintenance, designed to bypass CF free-tier limits |
| rsshub-never-die | RSSHub proxy with load balancing & failover | Cloudflare Workers, Vercel, Docker | One-click CF deploy; proxies to public RSSHub instances |
| ProfessorManhattan/rss-worker | CSS selectors → RSS feed generator | Cloudflare Workers | One-click deploy; turn any website into a feed via URL params |
| WorkersRSS (faiwongyip) | Lightweight RSS generation tool | Cloudflare Workers | 100k requests/day free; RSSHub alternative for personal use |
| RSS-proxy (damoeb) | Create RSS/Atom/JSON from static HTML | Docker / self-hosted | Needs a VPS or container host; not CF-native |
| FreshRSS | Full-featured self-hosted RSS reader | PHP / Docker / any web host | Heavier; needs a real server (VPS, Pi, etc.) |
| Miniflux | Minimalist RSS reader | Go binary + PostgreSQL | Single binary, ~100 MB RAM; needs a server |

**Cloudflare Workers free tier** (no credit card required): 100,000 requests/day, 10 ms CPU per request, free `workers.dev` subdomain. More than enough for personal RSS use.

**Vercel free tier** (no credit card): 100 GB bandwidth/month, 100 builds/month — also viable for the Node.js-based options.

If your goal is closest to CFRSS (a full reading experience on CF free tier), **RSSFlare** is the most comparable lightweight alternative. If you just need to generate feeds from websites that lack them, **ProfessorManhattan/rss-worker** is the simplest one-click option.

**Sources**

1. [GitHub - ituff/cfrss: A self-hosted RSS reader on Cloudflare Workers — Hono + D1, PWA offline reading, LLM summaries and translation, read-aloud, four themes, EN/中文 UI.](https://github.com/ituff/cfrss)
2. [Find free alternative to Cloudflare Workers for developers - 2026](https://freestuff.dev/alternative/cloudflare-workers/)

---

> [!question] Q3
>
> Can CFRSS sync with Feedly or other apps?

**No, CFRSS does not sync with Feedly or any other reader.** It's a standalone, self-contained reader — all your data (feeds, read state, bookmarks) lives in its own Cloudflare D1 database. It doesn't expose a Google Reader API, Fever API, or any other protocol that third-party clients would connect to.

**What it does support is OPML import/export.** You can:
1. Export your subscriptions from Feedly (Settings → Organize Sources → Export OPML)
2. Import that `.opml` file into CFRSS with one click

This is a **one-time migration** of your feed list only — not a live sync. Read/unread state, bookmarks, and categories don't transfer.

**If cross-device or cross-app sync matters to you**, CFRSS is the wrong tool. The sync-capable alternatives from the earlier table are:

| Option | Sync protocol | Clients that connect |
|---|---|---|
| FreshRSS | Google Reader API + native | NetNewsWire, Reeder, FeedFlow, Unread, RSS Guard, most mobile apps |
| Miniflux | Fever API + REST | FeedMe, Reeder, Unread, most mobile apps |
| Feedbin | Google Reader API | Nearly everything (NetNewsWire, Reeder, Unread, etc.) |

These all require a real server (VPS, Pi, Docker) and don't fit on Cloudflare Workers' free tier.

**TL;DR:** CFRSS is a "your data, your server, one person" reader. OPML gets you in, but there's no two-way sync with anything else.

**Sources**

1. [OPML Reading Workflow Guide: Export, Import, Sync](https://correctfeed.com/help/opml-reading-workflow-guide/)
2. [Export OPML from Feedly: Feedly OPML Export Guide](https://correctfeed.com/help/export-opml-from-feedly/)
3. [How to Export Feedly Subscriptions in OPML](https://zapier.com/blog/feedly-export-opml/)
4. [GitHub - ituff/cfrss: A self-hosted RSS reader on Cloudflare Workers — Hono + D1, PWA offline reading, LLM summaries and translation, read-aloud, four themes, EN/中文 UI.](https://github.com/ituff/cfrss)

---

> [!question] Q4
>
> 1\. what is google reader api?
> 2\. how does it compare to alternatives?

## 1. What is the Google Reader API?

It's the REST API that powered **Google Reader** (Google's RSS reader, shut down in 2013). After the service died, the API spec survived as a **de facto sync standard** between a server-side aggregator and client apps. Self-hosted readers like FreshRSS and Miniflux implement it so that third-party clients (Reeder, NetNewsWire, FeedMe, Unread, etc.) can connect.

**Core concepts:**

- **Streams** — logical views of your articles: `reading-list` (everything), `read`, `starred`, `annotated`, `broadcast`
- **Subscriptions** — your feed list, organized into **tags** (folders/labels)
- **Auth flow** — `ClientLogin` → session token → CSRF token for mutations
- **Key endpoints:**

| Endpoint | Purpose |
|---|---|
| `/reader/api/0/subscription/list` | List all feeds |
| `/reader/api/0/subscription/edit` | Subscribe / unsubscribe / move to folder |
| `/reader/api/0/stream/contents/:id` | Fetch article bodies |
| `/reader/api/0/stream/items/ids` | Fetch article IDs (lightweight) |
| `/reader/api/0/edit-tag` | Mark read/unread, star, annotate (supports batch) |
| `/reader/api/0/tag/list` | List folders/labels |
| `/reader/api/0/unread-count` | Unread counts per feed |

It supports JSON and XML output.

---

## 2. Google Reader API vs. Fever API

| | **Google Reader API** | **Fever API** |
|---|---|---|
| **Origin** | Google (2007–2013) | Fever (2009, discontinued) |
| **Subscription management** | ✅ Add, remove, rename, move to folders | ❌ Read-only — can't subscribe/unsubscribe |
| **Batch mark-as-read** | ✅ | ❌ |
| **Star / annotate** | ✅ | ❌ |
| **Tags / folders** | ✅ | Partial (groups only, no labels) |
| **Auth** | ClientLogin + CSRF token | HTTP Basic Auth (or MD5 key) |
| **Complexity** | Higher (more endpoints, more state) | Simpler (fewer endpoints) |
| **Client support** | Reeder, NetNewsWire, FeedMe, Unread, Fluent Reader, ReadYou, Capy Reader, most modern clients | Reeder (legacy), FeedMe, some older clients |
| **Server implementations** | FreshRSS, Miniflux, Tiny Tiny RSS (plugin), Bazqux Reader, The Old Reader | FreshRSS, Miniflux, Tiny Tiny RSS (plugin) |

**Bottom line:** FreshRSS's own docs call the Google Reader API "best" and Fever "limited features and less efficient." The Fever API can't manage subscriptions from the client, so you're locked into the web UI to add/remove feeds. The Google Reader API is the more capable and more widely adopted protocol today. If you're choosing a self-hosted server, pick one that implements GReader (FreshRSS or Miniflux) and you'll have the widest client compatibility.

**Sources**

1. [Google Reader API](https://kinlane.com/2011/09/13/google-reader-api/)
2. [FreshRSS · FreshRSS](https://freshrss.github.io/FreshRSS/en/users/06_Mobile_access.html)

---

> [!question] Q5
>
> write snippet code on how to deploy freshrss

FreshRSS is PHP-based, so it **can't run on Cloudflare Workers** — it needs a real server (VPS, Raspberry Pi, Docker host, etc.). The standard deployment is Docker Compose:

## Docker Compose

```yaml
# docker-compose.yml
services:
  freshrss:
    image: freshrss/freshrss:latest
    container_name: freshrss
    restart: unless-stopped
    ports:
      - "8080:80"
    volumes:
      - ./data:/var/www/FreshRSS/data
      - ./extensions:/var/www/FreshRSS/extensions
    environment:
      TZ: America/New_York
      CRON_MIN: "1,31"
```

```bash
# Create data dirs
mkdir -p data extensions

# Start
docker compose up -d

# Check logs
docker compose logs -f
```

Then open `http://<server-ip>:8080` and complete the web installer (language → DB → base URL → admin account).

## Optional: Auto-install (skip web UI)

```yaml
    environment:
      TZ: America/New_York
      CRON_MIN: "1,31"
      FRESHRSS_INSTALL: |
        --api_enabled
        --base_url https://rss.example.com
        --db-type sqlite
        --default_user admin
        --language en
      FRESHRSS_USER: |
        --user admin
        --password ${ADMIN_PASSWORD}
        --api_password ${API_PASSWORD}
        --email you@example.com
```

## Optional: PostgreSQL instead of SQLite

```yaml
services:
  freshrss:
    image: freshrss/freshrss:latest
    container_name: freshrss
    restart: unless-stopped
    volumes:
      - ./data:/var/www/FreshRSS/data
    environment:
      TZ: America/New_York
      CRON_MIN: "1,31"
      FRESHRSS_INSTALL: |
        --api_enabled
        --base_url https://rss.example.com
        --db-type pgsql
        --db-host db
        --db-user freshrss
        --db-password ${DB_PASSWORD}
        --db-base freshrss
        --default_user admin
        --language en
    depends_on:
      - db

  db:
    image: postgres:16-alpine
    container_name: freshrss-db
    restart: unless-stopped
    environment:
      POSTGRES_USER: freshrss
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: freshrss
    volumes:
      - ./pgdata:/var/lib/postgresql/data
```

## Exposing to the internet (free, no credit card)

**Cloudflare Tunnel** (free, no public IP needed):

```bash
# Install cloudflared
curl -fsSL https://pkg.cloudflare.com/cloudflare-main.gpg | sudo tee /usr/share/keyrings/cloudflare-main.gpg
echo 'deb [signed-by=/usr/share/keyrings/cloudflare-main.gpg] https://pkg.cloudflare.com/cloudflared any main' | sudo tee /etc/apt/sources.list.d/cloudflared.list
sudo apt update && sudo apt install -y cloudflared

# Create tunnel (command comes from Cloudflare dashboard)
sudo cloudflared service install <TUNNEL_TOKEN>
sudo systemctl enable --now cloudflared
```

Then in the Cloudflare dashboard, map `rss.yourdomain.com` → `http://localhost:8080`.

> **Tip:** If you put FreshRSS behind Cloudflare's proxy (orange cloud), disable **Rocket Loader** in the Cloudflare dashboard or the UI's JavaScript will break.

## Connecting a client

Once running, point your reader app at:

```
https://rss.yourdomain.com/api/greader.php
```

Use your **API password** (set during install or under Administration → Authentication), not your web login password.

**Sources**

1. [Self-Host FreshRSS · Linux Junkies](https://linuxjunkies.org/guides/self-host-freshrss)
2. [FreshRSS/Docker/freshrss/docker-compose.yml at edge · FreshRSS/FreshRSS](https://github.com/FreshRSS/FreshRSS/blob/edge/Docker/freshrss/docker-compose.yml)
3. [Self-hosting FreshRSS on a Raspberry Pi device](https://deepakness.com/blog/freshrss-on-pi/)

