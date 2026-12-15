/*
 * MeowStash -- Google Ads / Google Analytics conversion reporting.
 *
 * This is the second tracker on the site (the first is the cookieless
 * Umami instance in assets/js/umami.js). It exists for a different
 * reason than Umami:
 *
 *   - Umami answers "which pages bring visitors to the App Store?"
 *     and is cookieless, private, first-party.
 *   - Google answers "how many people did my ad campaign send here,
 *     and did they convert?" -- i.e. it is the only way to see whether
 *     an ad campaign is worth its money, because Ads only reports back
 *     on traffic that carries the campaign's click ID.
 *
 * The Google tag is loaded from Google's CDN (googletagmanager.com).
 * That is a runtime CDN dependency, which the site otherwise avoids --
 * but a self-hosted copy of gtag.js does not work: the tag fetches its
 * own configuration from Google at runtime, so the script has to come
 * from Google too. The build's "no CDN" assertion therefore exempts
 * this one file explicitly rather than pretending it does not exist.
 *
 * Consent: the tag is configured with analytics_storage granted and
 * ad_storage / ad_user_data / ad_personalization denied by default.
 * That makes it a cookieless, non-advertising measurement tag: it
 * still reports page views and conversion events, but it does not
 * build an advertising profile and it does not enable remarketing.
 * This matches what the privacy policy actually says.
 *
 * Everything here is best-effort: if the tag fails to load, the page
 * still works and the click still goes to the App Store.
 */
(function () {
  "use strict";

  // The App Store listing is the only conversion target on this site.
  var APP_STORE_RE = /apps\.apple\.com\/(?:[a-z]{2}\/)?app\/id6844024603/;

  function gtag() {
    // gtag.js reads this array; it is the documented queueing pattern.
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push(arguments);
  }

  window.gtag = window.gtag || gtag;

  function hasGoogleTag() {
    return typeof window.gtag === "function";
  }

  /**
   * The id to report to: the Ads tag id (AW-...), the GA4 id (G-...),
   * or both. Build.py writes them into window.__MEOWSTASH_GOOGLE_IDS
   * so this file stays id-agnostic and needs no rebuild when an id
   * changes.
   */
  function ids() {
    var cfg = window.__MEOWSTASH_GOOGLE_IDS || {};
    var out = [];
    if (cfg.ads) out.push(cfg.ads);
    if (cfg.ga4) out.push(cfg.ga4);
    return out;
  }

  /**
   * Fire the conversion event that marks an App Store click.
   *
   * Ads and Analytics want different `send_to` values:
   * - Ads: "<AW-id>/<conversion label>" -- the label identifies which
   *   conversion action in the account should receive the conversion.
   * - GA4: the bare event name. Appending the Ads label to a GA4 id
   *   produces a destination that does not exist, so the event would
   *   be silently dropped.
   */
  function reportConversion(label, value, currency) {
    var cfg = window.__MEOWSTASH_GOOGLE_IDS || {};
    var amount = typeof value === "number" ? value : 1;
    var money = currency || "USD";

    if (cfg.ads) {
      try {
        window.gtag("event", "conversion", {
          send_to: label ? cfg.ads + "/" + label : cfg.ads,
          value: amount,
          currency: money,
        });
      } catch (e) {
        /* analytics must never break the page */
      }
    }

    if (cfg.ga4) {
      try {
        window.gtag("event", "conversion", {
          send_to: cfg.ga4,
          value: amount,
          currency: money,
        });
      } catch (e) {
        /* analytics must never break the page */
      }
    }
  }

  /**
   * The App Store click is a navigation away from the page, so the
   * event has to be sent before the browser unloads. gtag's event
   * transport is asynchronous; the click handler cannot await it.
   * The standard fix is to let the click proceed and send the event
   * with transport_type beacon so the request survives the unload.
   */
  function sendAppStoreClick(path, label) {
    if (!hasGoogleTag()) return;
    try {
      window.gtag("event", "app_store_click", {
        event_category: "conversion",
        event_label: label || "app_store",
        page_path: path,
        transport_type: "beacon",
      });
    } catch (e) {
      /* ignore */
    }
    reportConversion(window.__MEOWSTASH_GOOGLE_CONVERSION_LABEL, 1, "USD");
  }

  function trackClicks() {
    document.addEventListener(
      "click",
      function (event) {
        var node = event.target;
        while (node && node !== document.body) {
          if (node.tagName === "A") {
            var href = node.getAttribute("href") || "";
            if (APP_STORE_RE.test(href)) {
              var text = (node.textContent || "").trim().replace(/\s+/g, " ");
              if (text.length > 60) text = text.slice(0, 60);
              sendAppStoreClick(window.location.pathname, text);
            }
            return;
          }
          node = node.parentNode;
        }
      },
      true,
    );
  }

  function init() {
    // Consent mode v2: measurement only. No ad storage, no ad user
    // data, no personalization -- so no remarketing audience can be
    // built from this site.
    if (window.gtag) {
      window.gtag("consent", "default", {
        ad_storage: "denied",
        ad_user_data: "denied",
        ad_personalization: "denied",
        analytics_storage: "granted",
        wait_for_update: 500,
      });
    }
    trackClicks();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
