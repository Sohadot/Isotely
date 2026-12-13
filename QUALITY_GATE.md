# Isotely — candidate release gate

Version: 1.0. Recorded: 2026-12-13. Current release status: **HOLD — browser acceptance not established**.

| Check | Evidence / requirement | State |
| --- | --- | --- |
| Strategic direction | Owner delegated the choice and implementation to management; thesis 3.0 records the chosen identity | Selected for candidate |
| Lexical precision | Direct dictionary headword and university historical entry; modern applications labelled illustrative | Source review completed |
| Preservation | Every file in the 47-entry manifest must match its recorded SHA-256 and historical source | Automated gate required |
| Structural quality | Registered route, working local targets, unique IDs, image dimensions, metadata and restrictive indexing | Automated gate required |
| Runtime privacy | Scriptless static page; no form, tracker, external font or automatic third-party request | Automated gate required |
| Desktop/mobile presentation | Render at desktop and mobile sizes; inspect first viewport, long copy, art framing, source block and footer; no clipping/overflow | **Not verified** |
| Keyboard and links | Traverse navigation, source anchors, acquisition links and focus states in a real browser | **Not verified** |
| Visual fidelity | Compare actual screenshots with the selected concept at native dimensions; document copy/layout/palette/type/asset comparison | **Not verified** |
| Hosted CI | Green checks on final candidate SHA | Required before merge |
| Production boundary | Check actual Pages source and resulting publication behavior before merge; do not infer a live release from this candidate | Pending |
| Social preview | PR #11 corrects #10's oversized image with a 95,435-byte, 1200 × 630 JPEG; both validators enforce the mobile contract and bounded preview-bot policy | App composer acceptance remains separate |

Browser limits observed during the backlog session: the extension control tool was unavailable; the cloud browser could not reach the local server; the system Chromium launcher points to a missing binary; the official Playwright browser download was unavailable. None is a visual pass. No access control was bypassed and no human test result is fabricated.

This is a domain identity/acquisition page. It does not publish comparative legal findings or biomedical conclusions. Any later product or research claim must satisfy its own evidence requirements rather than inheriting clearance from this page.

## 2026-12-13 — bounded social repair integration

PR #10 is a separate main-branch repair for the already public page: the existing body was unchanged. Pages deployment run 49093825790 succeeded for merge 12179456366eb8ff305c420e92f4001881a15cea. This candidate incorporates that main history without claiming its replacement layout has been reviewed or released. The default robots group still disallows all crawling; named social preview agents may fetch only the home URL, its query-string variants and the exact sharing PNG. Both pages retain noindex/nofollow. robots.txt is a crawler instruction, not access control.


## 2026-12-13 — WhatsApp delivery correction

The owner's Android screenshot disproved actual image rendering after the first repair. Its PNG exceeded WhatsApp's documented <600 KB limit. PR #11 uses the same artwork as a 95,435-byte baseline JPEG at a new versioned URL; the original PNG is retained. The shared validator now enforces a 200 KB budget, actual JPEG dimensions/type, metadata inside the first 300 KB of the head, and exact crawler scope. Source/HTTP compatibility remains distinct from a fresh WhatsApp composer observation. The full replacement landing remains Draft. See docs/SOCIAL_PREVIEW.md for the official source and export receipt.
