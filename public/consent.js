/**
 * Decides whether Google Analytics may run.
 *
 *  1. An opt-out always wins: the button on the privacy page, Global Privacy Control,
 *     or Google's US state privacy message.
 *  2. Where Google's consent message applies (EEA, UK, Switzerland), analytics needs a yes.
 *  3. Otherwise it runs only for time zones listed in NO_CONSENT_NEEDED. Anywhere else, or
 *     when the location is unclear, it stays off.
 *
 * @typedef {Object} GoogleConsentValues
 * @property {number} [analyticsStoragePurposeConsentStatus]
 *
 * @typedef {Object} GoogleUsStates
 * @property {() => number} [getInitialUsStatesOptOutStatus]
 * @property {{ OPTED_OUT?: number }} [InitialUsStatesOptOutStatusEnum]
 *
 * @typedef {Object} GoogleFundingChoices
 * @property {Array<Record<string, Function>>} [callbackQueue]
 * @property {() => GoogleConsentValues} [getGoogleConsentModeValues]
 * @property {Record<string, number>} [ConsentModePurposeStatusEnum]
 * @property {GoogleUsStates} [usstatesoptout]
 *
 * @typedef {Object} TcfEventData
 * @property {boolean} [gdprApplies]
 * @property {string} [eventStatus]
 */
(() => {
  const analyticsId = 'G-VFVBTRQMST';
  const analyticsDisabled = 'ga-disable-' + analyticsId;
  const OPT_OUT_KEY = 'da_analytics_opt_out';
  // United States, Australia and New Zealand. Keep in step with section 3 of the privacy page.
  const NO_CONSENT_NEEDED = /^(?:US\/.+|Australia\/.+|America\/(?:New_York|Detroit|Chicago|Denver|Boise|Phoenix|Los_Angeles|Anchorage|Juneau|Sitka|Metlakatla|Yakutat|Nome|Adak|Menominee|Louisville|Indianapolis|Fort_Wayne|Indiana\/.+|Kentucky\/.+|North_Dakota\/.+)|Pacific\/(?:Honolulu|Auckland|Chatham))$/;

  const win = /** @type {Window & { googlefc?: GoogleFundingChoices, dataLayer?: unknown[], __tcfapi?: (cmd: string, ver: number, cb: (data: TcfEventData, success: boolean) => void) => void } & Record<string, unknown>} */ (window);
  const fundingChoices = win.googlefc = win.googlefc || {};
  fundingChoices.callbackQueue = fundingChoices.callbackQueue || [];
  win[analyticsDisabled] = true;
  win.dataLayer = win.dataLayer || [];

  function gtag() { win.dataLayer.push(arguments); }
  gtag('consent', 'default', {
    ad_storage: 'denied',
    ad_user_data: 'denied',
    ad_personalization: 'denied',
    analytics_storage: 'denied'
  });

  let pageLoaded = false;
  let gdprApplies = false;
  let optedOutWithGoogle = false;
  /** @type {HTMLScriptElement | undefined} */
  let analyticsScript;

  function optedOutHere() {
    try { return localStorage.getItem(OPT_OUT_KEY) === '1'; } catch { return false; }
  }

  function noConsentNeeded() {
    try { return NO_CONSENT_NEEDED.test(Intl.DateTimeFormat().resolvedOptions().timeZone || ''); } catch { return false; }
  }

  function analyticsAllowed() {
    if (optedOutHere() || optedOutWithGoogle) return false;
    if (/** @type {any} */ (navigator).globalPrivacyControl) return false;

    const statuses = fundingChoices.ConsentModePurposeStatusEnum;
    if (statuses && typeof fundingChoices.getGoogleConsentModeValues === 'function') {
      const status = fundingChoices.getGoogleConsentModeValues()?.analyticsStoragePurposeConsentStatus;
      if (status === statuses.CONSENT_MODE_PURPOSE_STATUS_GRANTED) return true;
      const noAnswerNeeded = status === statuses.CONSENT_MODE_PURPOSE_STATUS_NOT_APPLICABLE ||
        status === statuses.CONSENT_MODE_PURPOSE_STATUS_NOT_CONFIGURED;
      if (!noAnswerNeeded) return false;
    }
    if (gdprApplies) return false;
    return pageLoaded && noConsentNeeded();
  }

  function clearAnalyticsCookies() {
    for (const cookie of document.cookie.split(';')) {
      const name = cookie.split('=')[0].trim();
      if (!/^_ga(?:_[A-Za-z0-9]+)?$/.test(name)) continue;
      const expired = name + '=; Max-Age=0; Path=/';
      document.cookie = expired;
      document.cookie = expired + '; Domain=' + window.location.hostname;
    }
  }

  // The page address without anything typed into a tool: share links keep input after the "#".
  // Only campaign tags (utm_...) are kept.
  function safePageLocation() {
    const kept = new URLSearchParams();
    new URLSearchParams(window.location.search).forEach((value, key) => {
      if (/^utm_[a-z_]+$/.test(key)) kept.append(key, value);
    });
    const query = kept.toString();
    return window.location.origin + window.location.pathname + (query ? '?' + query : '');
  }

  function updateAnalytics() {
    const allowed = analyticsAllowed();
    win[analyticsDisabled] = !allowed;
    showChoice();
    if (!allowed) {
      clearAnalyticsCookies();
      return;
    }
    if (analyticsScript) return;
    gtag('consent', 'update', { analytics_storage: 'granted' });
    gtag('js', new Date());
    gtag('config', analyticsId, {
      page_location: safePageLocation(),
      allow_google_signals: false,
      allow_ad_personalization_signals: false
    });
    analyticsScript = document.createElement('script');
    analyticsScript.async = true;
    analyticsScript.src = 'https://www.googletagmanager.com/gtag/js?id=' + analyticsId;
    document.head.append(analyticsScript);
  }

  // The opt-out button in section 3 of the privacy and cookies pages.
  function showChoice() {
    const button = document.querySelector('[data-analytics-toggle]');
    const status = document.querySelector('[data-analytics-status]');
    const off = optedOutHere();
    if (button) button.textContent = off ? 'Turn analytics back on' : 'Turn off analytics';
    if (status) {
      status.textContent = off
        ? 'You have turned off analytics in this browser.'
        : win[analyticsDisabled] ? 'Analytics is not running in this browser.' : 'Analytics is on in this browser.';
    }
  }

  document.addEventListener('DOMContentLoaded', () => {
    try { localStorage.removeItem('da_cookie_consent'); } catch {}
    showChoice();
    document.querySelector('[data-analytics-toggle]')?.addEventListener('click', () => {
      try {
        if (optedOutHere()) localStorage.removeItem(OPT_OUT_KEY);
        else localStorage.setItem(OPT_OUT_KEY, '1');
      } catch {}
      updateAnalytics();
    });
  });

  // Give Google's consent message a moment to say whether it applies to this visitor.
  window.addEventListener('load', () => {
    setTimeout(() => {
      pageLoaded = true;
      updateAnalytics();
    }, 1500);
  });

  fundingChoices.callbackQueue.push({
    CONSENT_MODE_DATA_READY: updateAnalytics
  });
  fundingChoices.callbackQueue.push({
    CONSENT_DATA_READY: () => {
      if (typeof win.__tcfapi !== 'function') return;
      win.__tcfapi('addEventListener', 2, (data, success) => {
        if (!success || !data?.gdprApplies) return;
        gdprApplies = true;
        setTimeout(updateAnalytics, 0);
      });
    }
  });
  fundingChoices.callbackQueue.push({
    INITIAL_US_STATES_OPT_OUT_DATA_READY: () => {
      const states = fundingChoices.usstatesoptout;
      if (typeof states?.getInitialUsStatesOptOutStatus !== 'function') return;
      optedOutWithGoogle = states.getInitialUsStatesOptOutStatus() === states.InitialUsStatesOptOutStatusEnum?.OPTED_OUT;
      updateAnalytics();
    }
  });
})();
