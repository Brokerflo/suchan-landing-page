# Suchan Renovations – standard bathroom landing page

Rebuild of the WordPress landing page at `bathroom.suchanrenovations.com`, written as plain HTML, CSS and JavaScript so it can be hosted in a GoHighLevel AI Studio project and edited through this repository by people or AI tools.

**Status (2026-12-11): staged, not live.** The site files were pushed to the AI Studio-synced repository `Brokerflo/gitbridge-hub` (commit `fc616e8`). The AI Studio preview has not been checked yet and nothing is published. The WordPress page is still the production page.

This is the *standard* landing page. The standalone estimator at `bathroom1.suchanrenovations.com` is a separate project and is not in this repository.

## What is in here

| Path | What it is |
|---|---|
| `index.html` | The landing page |
| `thank-you/index.html` | Thank-you page. Same path as the WordPress one (`/thank-you/`) |
| `privacy-policy/index.html` | Privacy policy, copied from the WordPress page (last updated May 19, 2026) |
| `assets/css/site.css` | All styles |
| `assets/js/config.js` | Tracking IDs, production hostname, thank-you path. No secrets |
| `assets/js/site.js` | Cookie consent, tracking loader, mobile menu, video, gallery |
| `docs/IMAGES.md`, `docs/image-map.json` | Every image the site loads, and the map used to re-host them |
| `tools/swap_image_urls.py` | Rewrites image URLs after re-hosting |

There is no build step and there are no dependencies. The header and footer are repeated in the three HTML files between `HEADER:START/END` and `FOOTER:START/END` comments. If you change one, change all three.

## Preview locally

```
python3 -m http.server 8000
```

Open http://localhost:8000/. Paths are root-relative (`/assets/...`), so open it through a server, not as a file.

## What changed from the WordPress page

Approved by Thomas Suchan:

- Primary call to action is **“See If Your Bathroom Qualifies for Our Next Renovation Opening”** (shortened to “See If Your Bathroom Qualifies” on small buttons).
- Availability wording is “while spots last”. No dates, countdowns or slot counts. Add a number only when Thomas confirms a real one.
- New **Complimentary Bathroom Renovation Planning Session** section with its six inclusions.
- **Our Process** now uses Thomas’s five steps, in his order.
- Mailing address added to the footer (labelled as a mailing address, not a showroom).

Everything else (copy, photos, reviews, FAQ, section order) was carried over as found. One typo was fixed (“custom bathroom renovations protection”). The “Terms of Service” footer text was dropped because it never linked anywhere.

Not changed, and worth a decision:

- The “Free heated floor, value of 5,000$” banner is the existing live artwork. It is an image, so its wording can only change by replacing the image.
- The CAD $45,000 minimum applies to the Grand Slam offer. That offer is not on this page, so the figure does not appear here.

## Form and thank-you behaviour

Both forms are the existing GHL **Contact Us** form (`Ije7UWY3MkbFnZX9K24f`) embedded as iframes with unique ids (`suchan-quote-top`, `suchan-quote-bottom`). `form_embed.js` is loaded once, at the end of `index.html`.

- A submission creates or updates the contact in the Suchan sub-account and triggers the existing workflow **Suchan | Contact form acknowledgment**. Nothing in this repository sends data anywhere else.
- The form’s fields, button label (“SEND” today), consent text and colours are edited in GHL, not here.
- **The redirect to `/thank-you/` is a setting on the GHL form** (Form → Options → On submit → Open URL). Until that is set to the final thank-you URL, a submission shows GHL’s inline confirmation and no conversion is recorded.

## Tracking

Copied from the WordPress page on 2026-12-11, IDs in `assets/js/config.js`:

| Tag | Where it runs |
|---|---|
| GA4 `G-Q105G9B1GF` | Every page |
| Google Ads phone conversion `AW-17452614340/V9HvCPXhxKMcEMSFh4JB` | Every page |
| Google Ads lead conversion `AW-17452614340/2l7QCLuCm4IbEMSFh4JB` (value 1.0 CAD) | `/thank-you/` only, once per page load |
| Meta Pixel `804143098619012` (PageView) | Every page, after the visitor accepts cookies |

- **Tracking runs only when the hostname is listed in `productionHosts`** (`bathroom.suchanrenovations.com`). Preview and staging URLs send nothing, so tests cannot create conversions.
- Google tags use Consent Mode: storage is denied until the visitor clicks Accept All. WordPress used the CookieYes plugin; this page has its own small banner because that plugin does not exist outside WordPress.
- The lead conversion fires on any load of `/thank-you/`, including a direct visit or a refresh. That is how the WordPress page behaves today; it was kept the same on purpose so the numbers stay comparable.
- None of this has been verified against Google Ads or Meta. Check with Tag Assistant and the Meta Pixel Helper on the production hostname before moving ad traffic.

## Images

AI Studio projects hold text files, so images are loaded by absolute URL from the WordPress uploads folder. **Those URLs die when the domain is pointed away from WordPress.** Before cutover:

1. Upload the images listed in `docs/IMAGES.md` to the GHL media library (originals are on the `image-originals` branch).
2. Put each new URL in `docs/image-map.json`.
3. Run `python3 tools/swap_image_urls.py`, check the output, then run it again with `--write`.

## How this reaches AI Studio

AI Studio cannot attach to an existing repository; it creates its own. The Suchan project ("GitBridge Hub") syncs both ways with **`Brokerflo/gitbridge-hub`**, branch `main`.

- That project is a TanStack Start app whose routes serve everything in its `public/` folder byte-for-byte (`src/lib/static-site.server.ts`). The site in this repository lives there as `public/index.html`, `public/thank-you/`, `public/privacy-policy/` and `public/assets/`.
- This repository is the master copy and holds the docs and tools. To ship a change: edit here, copy the changed site files into `public/` in `gitbridge-hub`, commit and push to `main`. AI Studio pulls new commits on its own (or use **Pull now** on its Git screen).
- Never force-push or rewrite history in `gitbridge-hub`; AI Studio loses its project history if you do.
- Do not put README, docs or tools inside `public/`. Everything in that folder is publicly served.
- `/thank-you/` answers with a redirect to `/thank-you` there. The tracking code treats both as the thank-you page.
- Whether publishing is a separate step from syncing has not been confirmed on this project yet. On an earlier project, syncing updated the editor and **Publish** updated the public link.

## Cutover checklist

1. AI Studio preview loads all three pages from `gitbridge-hub` (forms, menu, FAQ, gallery, video).
2. Images re-hosted and URLs swapped (see above).
3. GHL form redirect set to the final `/thank-you/` URL.
4. Test submission from the top form and the bottom form, on desktop and mobile: contact and answers in Conversations, one acknowledgment, redirect to thank-you.
5. Domain `bathroom.suchanrenovations.com` pointed at the AI Studio site. Keeping the same hostname and `/thank-you/` path means Google Ads final URLs and the conversion action do not need to change.
6. On the live hostname: confirm page tags and exactly one lead conversion per submission.
7. Keep the WordPress site intact until step 6 passes.

## Rollback

The first commit on `main` is the starting point for this build. To roll back a bad change, revert the commit in GitHub and publish again in AI Studio. To roll back the whole migration, point the domain back at WordPress.
