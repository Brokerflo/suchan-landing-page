# Suchan Renovations – standard bathroom landing page

Rebuild of the WordPress landing page at `bathroom.suchanrenovations.com`, written as plain HTML, CSS and JavaScript so it can be hosted in a GoHighLevel AI Studio project and edited through this repository by people or AI tools.

**Status (2026-12-11): staged in this repository only.** It is not connected to AI Studio yet and it is not live. The WordPress page is still the production page.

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

## Connecting to AI Studio and publishing

Not done yet. On the last project connected this way, AI Studio linked its project to a GitHub repository under the Brokerflo account, synced both ways, and still needed a manual **Publish** in AI Studio before the public site changed. Treat that as the expected behaviour, and confirm it on this project with one small visible edit before relying on it.

Expected update path once connected: edit a file here → commit to the synced branch → AI Studio pulls the change → Publish in AI Studio.

## Cutover checklist

1. Repository connected to an AI Studio project in the Suchan sub-account; preview URL loads all three pages.
2. Images re-hosted and URLs swapped (see above).
3. GHL form redirect set to the final `/thank-you/` URL.
4. Test submission from the top form and the bottom form, on desktop and mobile: contact and answers in Conversations, one acknowledgment, redirect to thank-you.
5. Domain `bathroom.suchanrenovations.com` pointed at the AI Studio site. Keeping the same hostname and `/thank-you/` path means Google Ads final URLs and the conversion action do not need to change.
6. On the live hostname: confirm page tags and exactly one lead conversion per submission.
7. Keep the WordPress site intact until step 6 passes.

## Rollback

The first commit on `main` is the starting point for this build. To roll back a bad change, revert the commit in GitHub and publish again in AI Studio. To roll back the whole migration, point the domain back at WordPress.
