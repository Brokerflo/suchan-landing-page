/* Quote form handler.
   The form markup and styling are the original Contact Form 7 ones. This file replaces the WordPress
   plumbing: it validates like CF7 did, sends the lead to the CRM the same way AI Studio forms do
   (an "external_form_submission" event), then opens the thank-you page. */
(function () {
  "use strict";
  var C = window.SUCHAN_FORM || {};
  var MSG = {
    required: "Please fill out this field.",
    email: "Please enter an email address.",
    tel: "Please enter a telephone number.",
    invalid: "One or more fields have an error. Please check and try again.",
    failed: "There was an error trying to send your message. Please try again later.",
    notConnected: "This form is not connected to the CRM yet, so nothing was sent."
  };

  function uuid() {
    try { if (window.crypto && crypto.randomUUID) return crypto.randomUUID(); } catch (e) {}
    return "sub-" + Math.random().toString(36).slice(2) + Date.now().toString(36);
  }
  function sessionId() {
    try {
      var m = document.cookie.match(/(?:^|;\s*)__vibe_sid=([0-9a-f-]{36})(?:;|$)/);
      if (m) return m[1];
    } catch (e) {}
    return uuid();
  }

  function clearErrors(form) {
    form.querySelectorAll(".wpcf7-not-valid-tip").forEach(function (n) { n.remove(); });
    form.querySelectorAll(".wpcf7-not-valid").forEach(function (n) {
      n.classList.remove("wpcf7-not-valid"); n.setAttribute("aria-invalid", "false");
    });
  }
  function fieldError(input, text) {
    input.classList.add("wpcf7-not-valid");
    input.setAttribute("aria-invalid", "true");
    var tip = document.createElement("span");
    tip.className = "wpcf7-not-valid-tip";
    tip.setAttribute("aria-hidden", "true");
    tip.textContent = text;
    input.parentNode.appendChild(tip);
  }
  function setState(form, state, text) {
    ["init", "submitting", "invalid", "failed", "sent"].forEach(function (c) { form.classList.remove(c); });
    form.classList.add(state);
    form.setAttribute("data-status", state);
    emit(form, state);
    var out = form.querySelector(".wpcf7-response-output");
    if (out) { out.textContent = text || ""; out.setAttribute("aria-hidden", text ? "false" : "true"); }
  }
  /* The theme listens for Contact Form 7's own events (for example to hide its loading spinner),
     so the same events are sent at the same moments. */
  var CF7_EVENT = { invalid: "wpcf7invalid", failed: "wpcf7mailfailed", sent: "wpcf7mailsent" };
  function emit(form, state) {
    var wrap = form.closest(".wpcf7");
    if (wrap && CF7_EVENT[state]) wrap.dispatchEvent(new CustomEvent(CF7_EVENT[state], { bubbles: true, detail: {} }));
  }

  function validate(form) {
    var ok = true;
    var name = form.elements["your-name"], phone = form.elements["your-phone"],
        email = form.elements["your-email"], project = form.elements["your-project"];
    [name, phone, email, project].forEach(function (f) {
      if (!f.value.trim()) { fieldError(f, MSG.required); ok = false; }
    });
    if (email.value.trim() && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email.value.trim())) { fieldError(email, MSG.email); ok = false; }
    if (phone.value.trim() && !/^[+]?[0-9() .\-]{7,}$/.test(phone.value.trim())) { fieldError(phone, MSG.tel); ok = false; }
    return ok;
  }

  function buildEvent(form) {
    var full = form.elements["your-name"].value.trim().replace(/\s+/g, " ");
    var parts = full.split(" ");
    var data = {
      first_name: parts[0] || "",
      last_name: parts.slice(1).join(" "),
      full_name: full,
      email: form.elements["your-email"].value.trim(),
      phone: form.elements["your-phone"].value.trim(),
      message: form.elements["your-project"].value.trim()
    };
    var labels = {
      first_name: "First name", last_name: "Last name", full_name: "Full Name",
      email: "Email Address", phone: "Phone Number", message: "Tell us about your project"
    };
    /* Contact custom fields, written by field ID exactly as the estimator does. */
    var F = C.customFields || {};
    function custom(key, value, label) { if (F[key] && value) { data[F[key]] = value; labels[F[key]] = label; } }
    var qs = new URLSearchParams(location.search);
    custom("projectDescription", data.message, "Project Description");
    custom("submissionId", uuid(), "Submission ID");
    custom("submittedAt", new Date().toISOString(), "Submitted At (ISO)");
    custom("utmSource", qs.get("utm_source"), "UTM Source");
    custom("utmMedium", qs.get("utm_medium"), "UTM Medium");
    custom("utmCampaign", qs.get("utm_campaign"), "UTM Campaign");
    custom("utmTerm", qs.get("utm_term"), "UTM Term");
    custom("utmContent", qs.get("utm_content"), "UTM Content");
    return {
      type: "external_form_submission",
      timestamp: Date.now(),
      formId: C.formId,
      formData: data,
      formLabels: labels,
      url: location.href,
      title: document.title,
      path: location.pathname,
      userAgent: navigator.userAgent,
      trackingId: C.trackingId,
      locationId: C.locationId,
      projectId: C.projectId,
      sessionId: sessionId(),
      properties: {
        deviceType: /Mobile|Android|iPhone/i.test(navigator.userAgent) ? "mobile" : "desktop",
        source: "ai_studio",
        projectId: C.projectId,
        formName: C.formName,
        formPlacement: form.getAttribute("data-suchan-form") || ""
      }
    };
  }

  function onSubmit(e) {
    e.preventDefault();
    var form = e.currentTarget;
    if (form.classList.contains("submitting")) return;
    clearErrors(form);
    if (!validate(form)) { setState(form, "invalid", MSG.invalid); return; }
    /* Honeypot: real visitors never see or fill this field. */
    if (form.elements["suchan-website"] && form.elements["suchan-website"].value) { location.href = C.thankYouUrl; return; }
    if (!C.endpoint || !C.trackingId || !C.projectId || !C.locationId) { setState(form, "failed", MSG.notConnected); return; }

    setState(form, "submitting", "");
    var body = new FormData();
    body.append("event", JSON.stringify(buildEvent(form)));
    fetch(C.endpoint, { method: "POST", headers: { version: "2021-07-28" }, body: body })
      .then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status);
        setState(form, "sent", "");
        location.href = C.thankYouUrl;
      })
      .catch(function () { setState(form, "failed", MSG.failed); });
  }

  function init() {
    document.querySelectorAll("form[data-suchan-form]").forEach(function (form) {
      /* Same spinner element Contact Form 7 adds next to the button. */
      var btn = form.querySelector(".wpcf7-submit");
      if (btn && !form.querySelector(".wpcf7-spinner")) {
        var sp = document.createElement("span"); sp.className = "wpcf7-spinner"; btn.insertAdjacentElement("afterend", sp);
      }
      var hp = document.createElement("input");
      hp.type = "text"; hp.name = "suchan-website"; hp.tabIndex = -1; hp.autocomplete = "off";
      hp.setAttribute("aria-hidden", "true");
      hp.style.cssText = "position:absolute!important;left:-9999px!important;width:1px;height:1px;opacity:0";
      form.appendChild(hp);
      form.addEventListener("submit", onSubmit);
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
