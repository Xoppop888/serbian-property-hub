# Source Compliance & Integration Checklist

| Source | ToS Checked | `robots.txt` Checked | Official / Partner API | Allowed Fields | Media & Description Rights | Integration Mode |
|---|---|---|---|---|---|---|
| `4zida.rs` | Checked ([Pravila i uslovi korišćenja](https://www.4zida.rs/pravila-i-uslovi-koriscenja)) | Enforced at runtime via `RobotFileParser` | No public open API; partner/agency feeds available by agreement | Title, price, currency, area, rooms, location, specs, URL; personal contact data restricted by ZZPL | Link-back to original listing; media storage requires permission (`storage_allowed=False` by default) | `partner_feed` (preferred) / `authorized_scrape` (robots-gated, disabled by default) |
| `nekretnine.rs` | Pending Phase 7 | Enforced at runtime via `RobotFileParser` | No public open API documented | Non-PII listing metadata only | Link-back; media storage disabled by default | `disabled` (Phase 7) |
| `halooglasi.com` | Pending Phase 7 | Enforced at runtime via `RobotFileParser` | Partner XML/API by agreement | Non-PII listing metadata only | Link-back; media storage disabled by default | `disabled` (Phase 7) |
| `cityexpert.rs` | Checked ([Terms of Use](https://cityexpert.rs/en/legal/terms-of-use)) | N/A — scraping explicitly prohibited by ToS | Written permission / partner agreement required | Only fields granted under written partner agreement | Copying/scraping images & content prohibited without written permission | `official_api` / `partner_feed` ONLY (scraping forbidden) |
| `sasomange.rs` | Pending Phase 7 | Enforced at runtime via `RobotFileParser` | Partner integration by agreement | Non-PII listing metadata only | Link-back; media storage disabled by default | `disabled` (Phase 7) |

## Compliance Rules
- Never bypass CAPTCHA, login walls, or rate limits.
- Every adapter checks `Source.is_enabled` and `robots.txt` before making HTTP requests.
- Personal contact info (`contact_info`) is only stored when explicitly permitted by the source's ToS/partner agreement.
- Photo storage (`storage_allowed`) defaults to `False` (hotlink/link-back only unless licensed).
