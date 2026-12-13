# Isotely — bounded landing release gate

Version: 1.1. Recorded: 2026-12-13. Current release status: **APPROVED FOR MERGE/PUBLICATION after final hosted CI — ISO-DEC-2026-12-13-04**.

| Check | Evidence / requirement | State |
| --- | --- | --- |
| Strategic direction | Owner delegated the choice and implementation to management; thesis 3.0 records the chosen identity | Approved identity scope |
| Lexical precision | Direct dictionary headword and university historical entry; modern applications labelled illustrative | Source review completed |
| Preservation | Every file in the 47-entry manifest must match its recorded SHA-256 and historical source | Passed; remains gating |
| Structural quality | Registered route, working local targets, unique IDs, image dimensions, metadata and restrictive indexing | Passed; remains gating |
| Runtime privacy | Scriptless static page; no form, tracker, external font or automatic third-party request | Passed; remains gating |
| Desktop/mobile presentation | Render at desktop and mobile sizes; inspect first viewport, long copy, art framing, source block and footer; no clipping/overflow | **Passed in hosted Chromium and actual screenshot review** |
| Keyboard and links | Traverse navigation, source anchors, acquisition links and focus states in a real browser | **Passed in hosted Chromium and actual screenshot review** |
| Visual fidelity | Compare actual screenshots with the selected concept at native dimensions; document copy/layout/palette/type/asset comparison | **Passed in hosted Chromium and actual screenshot review** |
| Hosted CI | Green checks on final candidate SHA | Required before merge |
| Production boundary | Existing main-based Pages deployment observed on #10/#11; this landing is approved for that path, with live bytes checked after merge | No hosting or DNS change |
| Social preview | PR #11 corrects #10's oversized image with a 95,435-byte, 1200 × 630 JPEG; both validators enforce the mobile contract and bounded preview-bot policy | App composer acceptance remains separate |

Browser limits observed during the backlog session: the extension control tool was unavailable; the cloud browser could not reach the local server; the system Chromium launcher points to a missing binary; the official Playwright browser download was unavailable. None is a visual pass. No access control was bypassed and no human test result is fabricated.

This is a domain identity/acquisition page. It does not publish comparative legal findings or biomedical conclusions. Any later product or research claim must satisfy its own evidence requirements rather than inheriting clearance from this page.

## 2026-12-13 — bounded social repair integration

PR #10 is a separate main-branch repair for the already public page: the existing body was unchanged. Pages deployment run 49093825790 succeeded for merge 12179456366eb8ff305c420e92f4001881a15cea. This candidate incorporates that main history without claiming its replacement layout has been reviewed or released. The default robots group still disallows all crawling; named social preview agents may fetch only the home URL, its query-string variants and the exact sharing PNG. Both pages retain noindex/nofollow. robots.txt is a crawler instruction, not access control.


## 2026-12-13 — WhatsApp delivery correction

The owner's Android screenshot disproved actual image rendering after the first repair. Its PNG exceeded WhatsApp's documented <600 KB limit. PR #11 uses the same artwork as a 95,435-byte baseline JPEG at a new versioned URL; the original PNG is retained. The shared validator now enforces a 200 KB budget, actual JPEG dimensions/type, metadata inside the first 300 KB of the head, and exact crawler scope. Source/HTTP compatibility remains distinct from a fresh WhatsApp composer observation. The full replacement landing remains Draft. See docs/SOCIAL_PREVIEW.md for the official source and export receipt.


## Current acceptance evidence and comparison

Read-only GitHub run [49097812928](https://github.com/Sohadot/Isotely/actions/runs/49097812928) used actual Chromium 160.0.8195.19. Its source head 834e98127597cfbf5f6c3b895c03312c1424ed70 and five rendered-file SHA-256 fingerprints are recorded in route-manifest.json. Artifact 16669203486 contains twelve screenshots plus observations.json; ZIP SHA-256 f552b766624f149e4d23076d3956b35d9b728cb64f4432bee5853b2d487ed86e. The artifact expires after 30 days; the source fingerprints and decision remain in version history.

| Design dimension | Observed comparison | Decision |
| --- | --- | --- |
| Copy and hierarchy | One clear Equivalence Across Boundaries H1; documented usages precede illustrative directions and acquisition | Matches specification |
| Layout and reflow | Two columns at 1440px; stacked content and full-width actions at 390px/320px; readable sources/footer, no horizontal clipping | Accepted |
| Palette and typography | Warm ivory, forest green, moss artwork; serif headings and clear sans-serif body | Matches specification |
| Artwork | Native generated 1536x1024 hero decodes and fits without cropping; original symbolic design retained | Accepted |
| Focus and interaction | Sixteen links traversed by Tab, visible outlines, functional skip link and four anchor flows at every size | Accepted |

GM/ChatGPT actually inspected desktop/mobile top/full pages, the narrow full page, and the acquisition/focus screenshots. This is an internal management visual acceptance, not an external expert review or physical-device test. There were no console errors/warnings, failed resources or automatic external requests. Contact/Escrow destinations were inspected without sending email or initiating a transaction. The remaining limitations are physical-device and cross-engine coverage, actual platform-card rendering, and any separate research/clearance claims. This current approval supersedes the earlier time-stamped Draft/HOLD entries above for this bounded landing only.
