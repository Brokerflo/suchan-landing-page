/* CRM connection for the quote forms on this page.
   These values are public identifiers (they are visible in any AI Studio page source), not secrets.
   trackingId and projectId are issued by AI Studio when the form is connected to the CRM.
   Until both are filled in, the form refuses to submit and says so, instead of pretending it worked. */
window.SUCHAN_FORM = {
  endpoint: "https://backend.leadconnectorhq.com/external-tracking/events",
  trackingId: "",
  locationId: "oMWPmKyEIhDcFHk6aW0r",
  projectId: "",
  formId: "suchan-bathroom-quote",
  formName: "Suchan Bathroom Landing Page Quote Form",
  thankYouUrl: "/thank-you/"
};
