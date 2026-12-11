/* CRM connection for the quote forms on this page.
   These values are public identifiers (they are visible in any AI Studio page source), not secrets.
   trackingId and projectId are issued by AI Studio when the form is connected to the CRM.
   Until both are filled in, the form refuses to submit and says so, instead of pretending it worked. */
window.SUCHAN_FORM = {
  endpoint: "https://backend.leadconnectorhq.com/external-tracking/events",
  trackingId: "tk_e6c99baa73dc452b890c40ae438b9d30",
  locationId: "oMWPmKyEIhDcFHk6aW0r",
  projectId: "1797012737764643459",
  formId: "suchan-bathroom-quote",
  formName: "Suchan Bathroom Landing Page Quote Form",
  thankYouUrl: "/thank-you/",
  /* Contact custom fields in the Suchan sub-account, by field ID. Same fields the estimator writes to,
     so both forms feed the same contact record and the same kind of workflow. */
  customFields: {
    projectDescription: "72RGgc3b6s4JhDojR3k8",
    submissionId: "phkGpA1GDW9vDp051ayK",
    submittedAt: "dVleHx5A9cgqIM4XIXTT",
    utmSource: "lST144MabGQO1rLlFckj",
    utmMedium: "tvefiIaQkvxxB4zqqC1r",
    utmCampaign: "VD5udGt5rGr5yCIoEugO",
    utmTerm: "AgpXVijUi5dZNkOETPBg",
    utmContent: "dwANpkVvLHv5bQU8n1ua"
  }
};
