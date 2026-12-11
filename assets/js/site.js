/* Suchan Renovations landing page behaviour: consent, tracking, nav, video, gallery. No dependencies. */
(function () {
  'use strict';
  var C = window.SUCHAN_CONFIG || {};
  var isProd = (C.productionHosts || []).indexOf(location.hostname) > -1;
  var KEY = 'suchan_cookie_consent';

  function stored() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function store(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }

  /* ---------- Google tag with Consent Mode ---------- */
  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = gtag;
  gtag('consent', 'default', {
    ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'denied'
  });
  function grant() {
    gtag('consent', 'update', {
      ad_storage: 'granted', ad_user_data: 'granted', ad_personalization: 'granted', analytics_storage: 'granted'
    });
  }
  function loadScript(src) {
    var s = document.createElement('script'); s.async = true; s.src = src; document.head.appendChild(s);
  }
  var pixelLoaded = false;
  function loadPixel() {
    if (pixelLoaded || !isProd || !C.metaPixelId) return;
    pixelLoaded = true;
    /* Standard Meta Pixel base code */
    !function (f, b, e, v, n, t, s) {
      if (f.fbq) return; n = f.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); };
      if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = '2.0'; n.queue = [];
      t = b.createElement(e); t.async = !0; t.src = v; s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s);
    }(window, document, 'script', 'https://connect.facebook.net/en_US/fbevents.js');
    window.fbq('init', C.metaPixelId);
    window.fbq('track', 'PageView');
  }

  if (stored() === 'accepted') grant();
  if (isProd && C.ga4Id) {
    loadScript('https://www.googletagmanager.com/gtag/js?id=' + C.ga4Id);
    gtag('js', new Date());
    gtag('config', C.ga4Id);
    if (C.googleAdsPhoneConversion) {
      gtag('config', C.googleAdsPhoneConversion, { phone_conversion_number: C.phoneConversionNumber });
    }
    /* Lead conversion: thank-you page only, once per load (same behaviour as the WordPress page). */
    var onThankYou = location.pathname.replace(/\/?$/, '/') === (C.thankYouPath || '/thank-you/');
    if (onThankYou && C.googleAdsLeadConversion) gtag('event', 'conversion', C.googleAdsLeadConversion);
  }
  if (stored() === 'accepted') loadPixel();

  /* ---------- Cookie banner ---------- */
  document.addEventListener('DOMContentLoaded', function () {
    var banner = document.getElementById('cookie');
    if (banner) {
      if (!stored()) banner.classList.add('show');
      banner.addEventListener('click', function (e) {
        var choice = e.target.getAttribute('data-consent');
        if (!choice) return;
        store(choice);
        if (choice === 'accepted') { grant(); loadPixel(); }
        banner.classList.remove('show');
      });
    }

    /* ---------- Mobile nav ---------- */
    var toggle = document.querySelector('.nav-toggle'), nav = document.getElementById('nav');
    if (toggle && nav) {
      toggle.addEventListener('click', function () {
        var open = nav.classList.toggle('open');
        toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      });
      nav.addEventListener('click', function (e) {
        if (e.target.tagName === 'A') { nav.classList.remove('open'); toggle.setAttribute('aria-expanded', 'false'); }
      });
    }

    /* ---------- Testimonial video (loads YouTube only on click) ---------- */
    var video = document.querySelector('.video[data-youtube]');
    if (video) {
      video.querySelector('button').addEventListener('click', function () {
        var f = document.createElement('iframe');
        f.src = 'https://www.youtube-nocookie.com/embed/' + video.getAttribute('data-youtube') + '?autoplay=1&rel=0';
        f.title = 'Client testimonial video';
        f.allow = 'autoplay; encrypted-media; picture-in-picture'; f.allowFullscreen = true;
        video.innerHTML = ''; video.appendChild(f);
      });
    }

    /* ---------- Gallery lightbox ---------- */
    var box = document.getElementById('lightbox');
    if (box) {
      var big = box.querySelector('img');
      var close = function () { box.classList.remove('open'); big.removeAttribute('src'); };
      document.querySelectorAll('.gallery a').forEach(function (a) {
        a.addEventListener('click', function (e) {
          e.preventDefault(); big.src = a.href; big.alt = a.querySelector('img').alt; box.classList.add('open');
          box.querySelector('button').focus();
        });
      });
      box.addEventListener('click', function (e) { if (e.target !== big) close(); });
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
    }
  });
})();
