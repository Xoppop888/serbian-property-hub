# Source Compliance & Integration Checklist

| Source | ToS Checked | `robots.txt` Checked | Official / Partner API | Allowed Fields | Media & Description Rights | Integration Mode |
|---|---|---|---|---|---|---|
| `4zida.rs` | Checked; operator reports permission for scraping | Enforced at runtime via `RobotFileParser` | Partner feed or explicitly authorized public-page HTML parsing | Listing metadata and URL; personal contact data restricted by ZZPL | Link-back; media storage disabled by default | `partner_feed` / `authorized_scrape` |
| `nekretnine.rs` | Operator reports permission for scraping | Enforced at runtime via `RobotFileParser` | Authorized public-page HTML parsing | Non-PII listing metadata only | Link-back; media storage disabled by default | `authorized_scrape` |
| `halooglasi.com` | Operator reports written permission for scraping | Enforced at runtime via `RobotFileParser` | Authorized public-page HTML parsing | Non-PII listing metadata only | Link-back; media storage disabled by default | `authorized_scrape` |
| `cityexpert.rs` | Terms require written permission; operator reports permission | Enforced at runtime via `RobotFileParser` | Authorized public-page HTML parsing or partner feed | Only fields granted under written permission | Link-back; image URLs only, no copying | `authorized_scrape` only with written permission / `partner_feed` |
| `sasomange.rs` | Operator reports permission for scraping | Robots endpoint currently returned HTTP 410; paths are still checked when directives are available | Authorized public-page HTML parsing | Non-PII listing metadata only | Link-back; media storage disabled by default | `authorized_scrape` |

## Compliance Rules
- For City Expert, the ToS policy is “scraping explicitly prohibited” unless prior written permission covers the planned extraction and reuse. The operator reports permission for this project.
- Never bypass CAPTCHA, login walls, or rate limits.
- Every adapter checks `Source.is_enabled` and `robots.txt` before making HTTP requests.
- Personal contact info (`contact_info`) is only stored when explicitly permitted by the source's ToS/partner agreement.
- Photo storage (`storage_allowed`) defaults to `False` (hotlink/link-back only unless licensed).

## Connecting a Live Partner Feed or Authorized HTML Scraper

The Celery `parsers.run_enabled_sources` task reads source-specific endpoint and API-key settings from the worker environment (`FEED_<SOURCE>_URL` and `FEED_<SOURCE>_API_KEY`, where source names are `4ZIDA`, `NEKRETNINE`, `HALOOGLASI`, `CITYEXPERT`, and `SASOMANGE`). Set these only to an endpoint explicitly supplied or approved by the publisher/partner. Then enable the matching source and select `partner_feed` (City Expert must use `partner_feed` or `official_api`). Restart the backend and Celery worker after changing `.env`. For page-based collection, set integration mode to `authorized_scrape` and follow the Public HTML Parsing section below.

The adapter currently accepts either a JSON array of listing objects or a JSON object with an `items` array. Each object must include `id`, `url`, and `title`; supported fields include `description`, `deal_type`, `property_type`, `price`, `currency`, `city`, `district`, `address`, `area_sqm`, `rooms`, `floor`, `total_floors`, `year_built`, `heating`, `parking`, `terrace_balcony`, `furnished`, `images`, `latitude`, `longitude`, and `published_at`. API keys are sent as bearer tokens. Feed photos are linked but not copied; contact information is not persisted. Empty successful feed responses are ingested as zero records without archiving existing listings, to protect against accidental feed outages.

No partner credentials or feed URLs are included in the repository. The application intentionally does not scrape these commercial portals without documented authorization; a feed is live only after the publisher has granted access and the operator has configured the endpoint and source mode.

## Public HTML Parsing

The operator has confirmed that permission is available for all five sources. In the admin panel, enable each permitted source and set integration mode to `authorized_scrape`. The parser runs every 30 minutes through Celery Beat; admins can also queue a run with `POST /api/v1/admin/sources/run`. `parsers.run_enabled_sources` fetches configured public listing pages using visible HTML only, extracts listing-card links and metadata, and does not execute JavaScript or call private/internal APIs. It honors `robots.txt` for each requested URL and stops on HTTP 403/429 or challenge pages; it does not bypass CAPTCHA, login, WAF, or access controls.

The built-in first-page starting URLs are conservative Belgrade listing pages for 4zida and City Expert, and default category pages for the other providers. Configure comma-separated public listing-page URLs with `SCRAPE_4ZIDA_URLS`, `SCRAPE_NEKRETNINE_URLS`, `SCRAPE_HALOOGLASI_URLS`, `SCRAPE_CITYEXPERT_URLS`, and `SCRAPE_SASOMANGE_URLS` to select additional allowed pages or cities. The adapter reads at most 100 cards per configured page and de-duplicates by provider listing ID. No detail-page requests are made. Ensure every configured page is covered by your permission and not disallowed by that site's current robots.txt.

The initial fetch smoke test in the development environment parsed live listing cards from 4zida and City Expert. Nekretnine.rs and Halo Oglasi returned HTTP 403 challenge/access-denied responses, and Sasomange timed out in that environment. Those errors are treated as failures, never bypassed; availability can differ on the operator's production network. Empty or failed runs do not archive all existing listings.
