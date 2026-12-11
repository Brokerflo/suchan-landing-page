#!/usr/bin/env python3
"""Build an exact static mirror of the live WordPress landing page for AI Studio.

Input : the three live pages as served by WordPress (src/home.html, thank-you.html, privacy-policy.html)
Output: ../public/...  (text files only: HTML, CSS, JS)

What changes, and nothing else:
  * WP Rocket's runtime (delay-JS loader, lazy-load of images and CSS backgrounds) is undone so the page
    works as plain static files. Markup, theme CSS and theme JS are the originals.
  * Contact Form 7 / reCAPTCHA / redirect-plugin scripts are removed; the form markup is kept and
    assets/js/suchan-form.js submits it to the CRM instead.
  * Tracking scripts are kept verbatim but only run on the production hostname.
  * Cloudflare e-mail obfuscation is decoded; internal links are made host-relative.
Binary files (images, fonts) cannot live in an AI Studio project, so they stay on absolute URLs.
"""
import hashlib, html, json, os, pathlib, re, subprocess, sys, urllib.parse

HOST = "https://bathroom.suchanrenovations.com"
PROD_HOSTS = ["bathroom.suchanrenovations.com"]
ROOT = pathlib.Path(__file__).resolve().parent
SRC, OUT, CACHE = ROOT / "src", ROOT.parent / "public", ROOT / "cache"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
PAGES = {"home.html": "index.html", "thank-you.html": "thank-you/index.html", "privacy-policy.html": "privacy-policy/index.html"}
report = {"removed_scripts": [], "gated_scripts": 0, "lazy_imgs": 0, "assets": [], "binary_urls": set(), "emails": set()}


def fetch(url):
    CACHE.mkdir(exist_ok=True)
    f = CACHE / hashlib.sha1(url.encode()).hexdigest()
    if not f.exists():
        r = subprocess.run(["curl", "-sSL", "-m", "60", "-A", UA, "-o", str(f), "-w", "%{http_code}", url], capture_output=True, text=True)
        if r.stdout.strip() != "200":
            f.unlink(missing_ok=True)
            raise SystemExit(f"download failed {r.stdout} {url}")
    return f.read_bytes()


def local_path(url):
    """Site-relative path for a same-host text asset (query string dropped for the file name)."""
    p = urllib.parse.urlsplit(url)
    return urllib.parse.unquote(p.path)


def absolutize_css(css, base_url):
    def repl(m):
        q, u = m.group(1), m.group(2).strip()
        if u.startswith(("data:", "#")) or not u:
            return m.group(0)
        full = urllib.parse.urljoin(base_url, u)
        report["binary_urls"].add(full.split("#")[0])
        return f"url({q}{full}{q})"
    return re.sub(r"url\(\s*(['\"]?)([^'\")]+)\1\s*\)", repl, css)


def save_asset(url, kind):
    url = html.unescape(url)
    full = urllib.parse.urljoin(HOST + "/", url)
    path = local_path(full)
    data = fetch(full).decode("utf-8", errors="strict")
    if kind == "css":
        data = absolutize_css(data, full)
        assert "@import" not in data, f"@import in {full}"
    dest = OUT / path.lstrip("/")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(data, encoding="utf-8")
    if path not in report["assets"]:
        report["assets"].append(path)
    q = urllib.parse.urlsplit(full).query
    return path + ("?" + q if q else "")


def is_local(url):
    u = html.unescape(url)
    return u.startswith(HOST + "/") or (u.startswith("/") and not u.startswith("//"))


def cf_decode(h):
    k = int(h[:2], 16)
    return "".join(chr(int(h[i:i + 2], 16) ^ k) for i in range(2, len(h), 2))


REMOVE_IDS = {
    "rocket-browser-checker-js-after", "rocket-preload-links-js-extra", "rocket-preload-links-js-after",
    "rocket_lazyload_css-js-extra", "rocket_lazyload_css-js-after", "flatsome-wp-rocket-js", "flatsome-live-search-js",
    "uacf7-redirect-script-js-extra", "uacf7-redirect-script-js", "google-recaptcha-js", "wpcf7-recaptcha-js-before",
    "wpcf7-recaptcha-js", "wp-polyfill-js", "wp-hooks-js", "wp-i18n-js", "wp-i18n-js-after", "swv-js",
    "contact-form-7-js-before", "contact-form-7-js",
}
REMOVE_IF_CONTAINS = ["RocketLazyLoadScripts", "window.lazyLoadOptions", "const rocket_pairs", "MSIE|Internet Explorer"]
REMOVE_IF_SRC = ["email-decode.min.js", "/wp-rocket/assets/js/lazyload/"]
TRACKING_MARKERS = ["googletagmanager.com/gtag", "gtag(", "fbq("]


def process_scripts(doc):
    def repl(m):
        attrs, body = m.group(1), m.group(2)
        sid = (re.search(r'\bid=["\']([^"\']+)', attrs) or [None, ""])[1]
        typ = (re.search(r'\btype=["\']([^"\']+)', attrs) or [None, ""])[1]
        src = (re.search(r'\b(?:data-rocket-src|src)=["\']([^"\']+)', attrs) or [None, ""])[1]
        label = sid or (src[-60:] if src else re.sub(r"\s+", " ", body[:50]))
        if typ in ("text/template", "application/ld+json"):
            return m.group(0)
        if typ == "speculationrules" or sid in REMOVE_IDS or any(s in src for s in REMOVE_IF_SRC) \
                or (not src and any(s in body for s in REMOVE_IF_CONTAINS)):
            report["removed_scripts"].append(label)
            return ""
        # undo WP Rocket's script rewriting: plain scripts, original order, no defer
        attrs = re.sub(r'\s*type=["\'](?:text/rocketlazyloadscript|application/javascript|text/javascript)["\']', "", attrs)
        attrs = attrs.replace("data-rocket-src=", "src=")
        attrs = re.sub(r"\s+data-rocket-defer\b", "", attrs)
        attrs = re.sub(r"\s+defer\b(=[\"'][^\"']*[\"'])?", "", attrs)
        attrs = re.sub(r"\s+nitro-exclude\b", "", attrs)
        attrs = re.sub(r"\s+data-minify=[\"'][^\"']*[\"']", "", attrs)
        if src and is_local(src):
            attrs = attrs.replace(src, save_asset(src, "js"))
        if any(t in src or (not src and t in body) for t in TRACKING_MARKERS):
            report["gated_scripts"] += 1
            return f'<script type="text/plain" data-suchan-prod-only{attrs}>{body}</script>'
        return f"<script{attrs}>{body}</script>"
    return re.sub(r"<script\b([^>]*)>(.*?)</script>", repl, doc, flags=re.S)


ACTIVATOR = (
    "<script>/* Tracking runs only on the production hostname, so previews and tests never reach GA, Google Ads or Meta. */"
    "(function(){if(" + json.dumps(PROD_HOSTS) + ".indexOf(location.hostname)===-1)return;"
    "var l=document.querySelectorAll('script[type=\"text/plain\"][data-suchan-prod-only]');"
    "for(var i=0;i<l.length;i++){var o=l[i],n=document.createElement('script');"
    "for(var j=0;j<o.attributes.length;j++){var a=o.attributes[j];if(a.name!=='type'&&a.name!=='data-suchan-prod-only')n.setAttribute(a.name,a.value);}"
    "if(!o.src)n.text=o.text;else n.async=false;o.parentNode.replaceChild(n,o);}})();</script>"
)


def process_images(doc):
    def repl(m):
        tag = m.group(0)
        if "data-lazy-src=" not in tag:
            return tag
        lazy = re.search(r'data-lazy-src="([^"]*)"', tag).group(1)
        tag = re.sub(r'\ssrc="data:image/svg\+xml[^"]*"', "", tag)
        tag = tag.replace(f'data-lazy-src="{lazy}"', f'src="{lazy}"')
        tag = tag.replace("data-lazy-srcset=", "srcset=").replace("data-lazy-sizes=", "sizes=")
        if "loading=" not in tag:
            tag = tag.replace("<img ", '<img loading="lazy" ', 1)
        report["lazy_imgs"] += 1
        return tag
    doc = re.sub(r"<img\b[^>]*>", repl, doc)
    # the <noscript> copies WP Rocket added next to each lazy image
    doc = re.sub(r"<noscript>\s*<img\b[^>]*>\s*</noscript>", lambda m: "" if "facebook.com/tr" not in m.group(0) else m.group(0), doc)
    doc = re.sub(r'<noscript>\s*<style id="rocket-lazyload-nojs-css">.*?</style>\s*</noscript>', "", doc, flags=re.S)
    assert "data-lazy-src" not in doc, re.findall(r".{80}data-lazy-src.{80}", doc)[:2]
    return doc


def process(doc, name):
    # 1. scripts
    doc = process_scripts(doc)
    last = [m for m in re.finditer(r'<script type="text/plain" data-suchan-prod-only[^>]*>.*?</script>', doc, flags=re.S)]
    if last:
        # activate after the last tracking tag that sits in <head>; body-level ones (thank-you conversion) get their own
        head_end = doc.index("</head>")
        heads = [m for m in last if m.end() <= head_end]
        bodies = [m for m in last if m.end() > head_end]
        inserts = ([heads[-1].end()] if heads else []) + ([bodies[-1].end()] if bodies else [])
        for pos in sorted(inserts, reverse=True):
            doc = doc[:pos] + ACTIVATOR + doc[pos:]
    # 2. stylesheets -> local text files
    def css_repl(m):
        tag = m.group(0)
        if "stylesheet" not in tag:
            return tag
        href = re.search(r'href=["\']([^"\']+)', tag).group(1)
        return tag.replace(href, save_asset(href, "css")) if is_local(href) else tag
    doc = re.sub(r"<link\b[^>]*>", css_repl, doc)
    # 3. inline <style>: absolute URLs for anything relative, and switch CSS backgrounds back on
    doc = re.sub(r"<noscript>\s*(<style id=\"wpr-lazyload-bg-nostyle\">.*?</style>)\s*</noscript>", r"\1", doc, flags=re.S)
    assert '<style id="wpr-lazyload-bg-nostyle">' in doc
    doc = re.sub(r"(<style\b[^>]*>)(.*?)(</style>)", lambda m: m.group(1) + absolutize_css(m.group(2), HOST + "/") + m.group(3), doc, flags=re.S)
    doc = re.sub(r'(\sstyle=")([^"]*url\([^"]*)(")', lambda m: m.group(1) + absolutize_css(m.group(2), HOST + "/") + m.group(3), doc)
    # 4. images
    doc = process_images(doc)
    doc = re.sub(r'\sdata-wpr-lazyrender="[^"]*"', "", doc)
    doc = re.sub(r"<link\b[^>]*data-rocket-preload[^>]*as=\"image\"[^>]*>", "", doc)   # duplicate of the theme's own preload
    # 5. root-relative binary references -> absolute; record every binary URL the page uses
    doc = re.sub(r'((?:src|href|srcset|content)=["\'])(/wp-content/uploads/)', lambda m: m.group(1) + HOST + m.group(2), doc)
    for u in re.findall(re.escape(HOST) + r"/wp-content/[^\s\"'<>)]+\.(?:png|jpe?g|gif|webp|svg|ico|woff2?|ttf|eot)", doc):
        report["binary_urls"].add(u)
    # 6. Cloudflare e-mail obfuscation
    def mail_a(m):
        e = cf_decode(m.group(1)); report["emails"].add(e); return f'href="mailto:{e}"'
    doc = re.sub(r'href="/cdn-cgi/l/email-protection#([0-9a-f]+)"', mail_a, doc)
    def mail_span(m):
        e = cf_decode(m.group(2)); report["emails"].add(e); return e
    doc = re.sub(r'<(span|a)\b[^>]*data-cfemail="([0-9a-f]+)"[^>]*>.*?</\1>', mail_span, doc, flags=re.S)
    assert "email-protection" not in doc and "__cf_email__" not in doc
    # 7. internal page links stay on whatever host serves the site
    def a_repl(m):
        tag = m.group(0)
        return re.sub(r'href="' + re.escape(HOST) + r'(/(?!wp-content/)[^"]*)"', r'href="\1"', tag)
    doc = re.sub(r"<a\b[^>]*>", a_repl, doc)
    # 8. WordPress discovery links that would be dead on a static host
    doc = re.sub(r'<link\b[^>]*rel=["\'](?:https://api\.w\.org/|EditURI|shortlink|alternate|pingback|profile)["\'][^>]*>\s*', "", doc)
    doc = re.sub(r'<link\b[^>]*(?:wp-json|xmlrpc\.php|/feed/)[^>]*>\s*', "", doc)
    # 9. theme JS: load its on-demand chunks from this site
    old = '"assets_url":"' + HOST + '/wp-content/themes/flatsome/assets/"'
    assert old in doc
    doc = doc.replace(old, '"assets_url":"/wp-content/themes/flatsome/assets/"')
    for chunk in ("popups", "slider", "tooltips", "lottie", "countup"):
        save_asset(f"{HOST}/wp-content/themes/flatsome/assets/js/chunk.{chunk}.js", "js")
    def prefetch_repl(m):
        href = re.search(r"href=['\"]([^'\"]+)", m.group(0)).group(1)
        if "/js/chunk." in href:
            return m.group(0).replace(HOST, "")
        return ""   # prefetch of the unminified theme bundle, which the page never executes
    doc = re.sub(r"<link rel='prefetch'[^>]*>\s*", prefetch_repl, doc)
    # 10. the quote form: same markup and styling, new plumbing
    n_forms = 0
    def form_repl(m):
        nonlocal n_forms
        n_forms += 1
        f = m.group(0)
        f = re.sub(r'<fieldset class="hidden-fields-container">.*?</fieldset>', "", f, flags=re.S)
        f = re.sub(r'<form action="[^"]*"', '<form action="/thank-you/" data-suchan-form="' + ("top" if n_forms == 1 else "bottom") + '"', f, count=1)
        return f
    doc = re.sub(r"<form\b[^>]*class=\"wpcf7-form[^>]*>.*?</form>", form_repl, doc, flags=re.S)
    doc = doc.replace('<div class="wpcf7 no-js"', '<div class="wpcf7 js"')
    if n_forms:
        doc = doc.replace("</body>", '<script src="/assets/js/suchan-form-config.js"></script>\n<script src="/assets/js/suchan-form.js"></script>\n</body>')
    print(f"{name}: forms={n_forms} bytes={len(doc)}")
    return doc


def main():
    for src, dest in PAGES.items():
        doc = (SRC / src).read_text(encoding="utf-8")
        doc = process(doc, src)
        p = OUT / dest
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(doc, encoding="utf-8")
    import shutil
    shutil.copytree(ROOT / "extra", OUT, dirs_exist_ok=True)
    report["binary_urls"] = sorted(report["binary_urls"]); report["emails"] = sorted(report["emails"])
    report["removed_scripts"] = sorted(set(report["removed_scripts"]))
    (ROOT / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("assets:", len(report["assets"]), "| binary urls:", len(report["binary_urls"]), "| lazy imgs:", report["lazy_imgs"], "| gated tracking tags:", report["gated_scripts"])
    print("removed:", report["removed_scripts"])


if __name__ == "__main__":
    main()
