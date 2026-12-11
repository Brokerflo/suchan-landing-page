/* Environment-specific values. No secrets belong in this file: everything here is already public in the page source.
   Tracking IDs were copied from the live WordPress page (bathroom.suchanrenovations.com) on 2026-12-11. */
window.SUCHAN_CONFIG = {
  // Tracking only runs on these hostnames, so staging/preview visits and test thank-you loads never reach GA, Google Ads or Meta.
  productionHosts: ['bathroom.suchanrenovations.com'],

  ga4Id: 'G-Q105G9B1GF',
  googleAdsPhoneConversion: 'AW-17452614340/V9HvCPXhxKMcEMSFh4JB',
  phoneConversionNumber: '514-458-8384',
  // Fired once per load of /thank-you/ (same as the live WordPress thank-you page).
  googleAdsLeadConversion: { send_to: 'AW-17452614340/2l7QCLuCm4IbEMSFh4JB', value: 1.0, currency: 'CAD' },
  metaPixelId: '804143098619012',

  thankYouPath: '/thank-you/'
};
