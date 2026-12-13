# Sharing-image delivery contract

## WhatsApp correction — 13 December 2026

The first public sharing repair supplied valid OG/X metadata but did not satisfy
WhatsApp's documented image-size constraint. The owner's Android screenshot
showed a text card without an image. The original PNG was **1,540,546 bytes**;
the official WhatsApp specification requires an image **under 600 KB**.
That is a demonstrated compatibility defect; source HTTP 200 alone did not
establish that the app had rendered a thumbnail.

Primary reference, read 2026-12-13:
https://developers.facebook.com/documentation/business-messaging/whatsapp/link-previews

The specification also requires a nonempty title/description/canonical URL in
the head within the first 300 KB, an absolute image URL, width at least 300 px,
and aspect ratio at most 4:1. The shared contract uses a stricter 200,000-byte
image budget and dimensions suitable for other social platforms too.

## Published asset

- New path: `/assets/images/isotely-social-2026-12-v2.jpg`
- JPEG, baseline encoding, **1200 × 630**, **95,435 bytes**.
- SHA-256: `ede48c259dc5b849fc80faec52925a9fa35cb9da8afe254a456a9302f9486be3`
- Same existing artwork, exported for delivery; no new illustration or redesign.
- Original PNG retained at its original path for provenance and existing links.
- One primary image URL, shared by OG and X metadata; its URL is versioned.
- Social title/description use the selected Equivalence Across Boundaries identity.
- Default crawler block and page noindex/nofollow retained. Named social preview
  agents can fetch only the root/query variants and the two exact image files.

Export command (ImageMagick):

```sh
magick assets/images/isotely-social-2026-12.png -resize 1200x630 -background '#f5f0e6' -gravity center -extent 1200x630 -strip -interlace none -sampling-factor 4:4:4 -quality 88 assets/images/isotely-social-2026-12-v2.jpg
```

## Verification boundary

`python3 scripts/check_social_preview.py` checks actual JPEG dimensions and MIME
contract, byte budget, head placement, OG/X URLs, noindex and exact crawler scope.
Eleven regression tests include oversize images, disguised formats and misplaced
metadata. Hosted CI and live HTTP checks must pass after publication.

Actual WhatsApp acceptance requires composing a new message containing the URL
and observing the preview without sending it. The official guide asks to wait up
to ten seconds. A query-string URL may be used as a fresh diagnostic fetch;
canonical and og:url remain the undecorated root. Such a fetch is not proof of
cache invalidation or actual app rendering. Old sent messages are not a fresh test.
The replacement landing in Draft PR #9 retains its separate browser-release hold.
