# Suchan Renovations – standard bathroom landing page

An exact static mirror of the WordPress landing page at `bathroom.suchanrenovations.com`, hosted in a GoHighLevel AI Studio project and edited through GitHub.

**Status (2026-12-11): staged, not live.** The mirror is in the AI Studio-synced repository `Brokerflo/gitbridge-hub`. AI Studio has connected the quote form to the CRM (project `1797012737764643459`), but no real test lead has been sent and the follow-up workflow has no trigger for it yet. Nothing is published and WordPress is still the production page.

This is the *standard* landing page. The estimator at `bathroom1.suchanrenovations.com` is a separate AI Studio project.

## What is in here

| Path | What it is |
|---|---|
| `public/` | The site, exactly as it must sit in the AI Studio project's `public/` folder |
| `public/index.html`, `public/thank-you/`, `public/privacy-policy/` | The three live pages as WordPress serves them |
| `public/wp-content/`, `public/wp-includes/` | The original theme and plugin CSS and JS (text files) |
| `public/assets/js/suchan-form.js` | Submits the quote form to the CRM. The only new behaviour on the site |
| `public/assets/js/suchan-form-config.js` | CRM connection values for the form |
| `build/build_mirror.py` | Rebuilds `public/` from the WordPress snapshots in `build/src/` |
| `build/extra/` | Source of the two form files; copied into `public/` by the build |
| `docs/ASSETS.md`, `docs/asset-map.json` | Every image and font the site loads, and the map for re-hosting them |
| `tools/swap_asset_urls.py` | Rewrites image and font URLs after re-hosting |

The earlier hand-built version with Thomas Suchan's copy changes (new CTA, planning session section, five-step process) is in this repository's history at commit `b1fd4b4`.

## What differs from WordPress

Checked by pixel comparison against the live site on desktop (1440 px) and mobile (390 px): the three pages match, apart from one-pixel noise in the footer.

Only these things were changed, all by `build/build_mirror.py`:

1. **WP Rocket's runtime is undone.** Its delayed-JavaScript loader and lazy-loading of images and CSS backgrounds need WordPress, so scripts are plain scripts in their original order and images use their real `src`.
2. **The form's plumbing.** Contact Form 7, reCAPTCHA and the redirect plugin are removed. The form markup and styling are untouched; `suchan-form.js` validates with the same messages, sends the lead to the CRM, then opens `/thank-you/`. A hidden honeypot field replaces reCAPTCHA.
3. **Tracking is gated to production.** The GA4, Google Ads and Meta Pixel tags are the original code, but they only run when the hostname is `bathroom.suchanrenovations.com`. Previews and tests send nothing.
4. **Small static-hosting fixes.** Cloudflare's e-mail obfuscation is decoded, internal links are host-relative, and the theme loads its on-demand scripts from this site.

Images and fonts are not in the project (AI Studio stores text only). They load by absolute URL from the WordPress host.

## The quote form

`suchan-form.js` posts an `external_form_submission` event to `https://backend.leadconnectorhq.com/external-tracking/events`, the same call AI Studio's own connected forms make (copied from the working estimator project in this sub-account).

- Fields sent: first name, last name, full name, email, phone, message, plus page URL (so UTM and click IDs come along) and which form was used (top or bottom).
- It also writes to contact custom fields by ID, the same ones the estimator uses: Project Description (the message), Submission ID, Submitted At and the five UTM fields. The IDs are in `suchan-form-config.js`.
- The form has no consent checkbox, same as on WordPress, so it never sets Marketing Opt-In. Leads from it do not qualify for the nurture sequence unless that changes.
- `trackingId` and `projectId` in `suchan-form-config.js` were set by AI Studio's "Connect to CRM" step. If either is empty the form shows "This form is not connected to the CRM yet" and sends nothing.
- A submission arrives in GHL as an AI Studio form submission, not as the native "Contact Us" form. The acknowledgment workflow therefore needs an **AI Studio Form Submitted** trigger for this project.
- Tested so far only against a mocked endpoint. No real lead has been sent.

## Tracking

Unchanged from WordPress: GA4 `G-Q105G9B1GF`, Google Ads phone conversion `AW-17452614340/V9HvCPXhxKMcEMSFh4JB`, Meta Pixel `804143098619012` on every page, and the Google Ads lead conversion `AW-17452614340/2l7QCLuCm4IbEMSFh4JB` (1.0 CAD) once per load of the thank-you page. The CookieYes banner is the original script.

In a simulated production hostname the tags load and the conversion fires once on the thank-you page. Nothing has been verified in Google Ads or Meta.

## How this reaches AI Studio

AI Studio cannot attach to an existing repository; it creates its own. The Suchan project ("GitBridge Hub") syncs both ways with **`Brokerflo/gitbridge-hub`**, branch `main`. That project serves its `public/` folder byte-for-byte (`src/lib/static-site.server.ts`).

To ship a change: edit here, copy `public/` into `gitbridge-hub`, commit and push to `main`. AI Studio pulls new commits on its own.

- Never force-push or rewrite history in `gitbridge-hub`.
- Everything in `public/` is publicly served. Keep docs and tools out of it.
- `/thank-you/` redirects to `/thank-you` there. Both work.
- To refresh from WordPress: save the three pages into `build/src/`, run `python3 build/build_mirror.py`, review the diff.

## Before going live

1. Connect the form to the CRM and add the workflow trigger; send a test lead from both forms on desktop and mobile.
2. Re-host images and fonts (`docs/ASSETS.md`), then run `tools/swap_asset_urls.py`.
3. Publish in AI Studio and check the published URL, not only the preview.
4. Point `bathroom.suchanrenovations.com` at the AI Studio site. Same hostname and `/thank-you/` path, so Google Ads URLs and the conversion action stay as they are.
5. On the live hostname, confirm the tags and exactly one lead conversion per submission.
6. Keep WordPress intact until step 5 passes.

Rollback: revert the commit in `gitbridge-hub` and publish again, or point the domain back at WordPress.
