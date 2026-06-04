# docs/assets — visuals for GitHub

## Product screenshots (`product/`)

Downloaded from the public [plugilo.com](https://www.plugilo.com) landing page (Azure blob CDN URLs, May 2026). Used for assessment context only — not an official brand kit.

| File | Source page section |
|------|---------------------|
| `hero-section.webp` | Hero — “Save anything. Share with anyone.” |
| `step-1-find.webp` | Three steps — Find it |
| `step-2-plug.webp` | Three steps — plug it |
| `step-3-stack.webp` | Three steps — Stack it |
| `pluggy-step-1.webp` | Mascot (step 1) |
| `feature-cross-device.webp` | Built for how you work — Cross-device |
| `feature-shareable.webp` | Shareable |
| `feature-verified-ai.webp` | Verified & AI-powered |
| `plugilo-cover.jpg` | Open Graph / org logo |

**Why local files:** GitHub markdown often blocks hotlinking to third-party CDNs or breaks on auth redirects; committed assets render consistently in README and `09-proposed-solution-deep-dive.md`.

## Architecture SVGs (root of `assets/`)

ByteByteGo-inspired **static SVG** — no JavaScript, no Mermaid CDN — for reliable rendering in GitHub preview:

| File | Purpose |
|------|---------|
| `plugilo-hero-banner.svg` | README header |
| `data-platform-8-steps.svg` | Executive pipeline + product mapping |
| `card-change-propagation.svg` | `card.updated` fan-out |
| `multi-store-roles.svg` | Why PG + Mongo + ES + Qdrant + Redis + S3 |

To refresh product images:

```powershell
# From repo root — example
curl.exe -sL "https://plgprdsa05.blob.core.windows.net/plugilo/ep/landing3/hero_section.webp" -o docs/assets/product/hero-section.webp
```
