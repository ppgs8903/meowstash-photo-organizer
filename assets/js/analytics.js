/*
 * MeowStash site analytics.
 *
 * One cookieless, first-party-hosted tracker (Umami) plus two events:
 *
 *   cta_clicked      -- a visitor clicks any "get the app" call to action.
 *                       This is the FIRST touch and it happens on every
 *                       page: most pages route their CTA to /download/,
 *                       which then links out to the App Store.
 *   app_store_click  -- a visitor clicks a link that leaves for the
 *                       App Store. This is the LAST touch.
 *
 * Tracking the first touch as well as the last is what makes the funnel
 * readable: without it, a visitor who arrives on /compare/ and converts
 * on /download/ would look like a single undifferentiated click.
 *
 * Why this shape:
 * - The site ships every asset itself (no runtime CDN), so the tracker is
 *   vendored into assets/js/ rather than pulled from a CDN at runtime.
 * - The tracker is cookie-less and stores no cross-site identifier, so the
 *   site's "no account, no tracking" privacy claim stays true and no cookie
 *   consent banner is required.
 * - Pageviews are automatic. The only events we care about are the two
 *   clicks above, because the whole site exists to drive App Store clicks.
 */
(function () {
  "use strict";

  // The App Store listing is the only conversion target on this site.
  var APP_STORE_RE = /apps\.apple\.com\/(?:[a-z]{2}\/)?app\/id6844024603/;

  // Text on a link (or its ancestors) that marks it as a download CTA.
  var CTA_RE = /(download|app store|get ios|get the app|install|subscribe|扫码|app store 下载|立即下载)/i;

  function isAppStoreLink(el) {
    if (!el || !el.getAttribute) return false;
    var href = el.getAttribute("href") || "";
    return APP_STORE_RE.test(href);
  }

  // A CTA is either a link to the store, or a link whose label says
  // "download" / "app store" / "subscribe".
  function isCtaLink(el) {
    if (!el || el.tagName !== "A") return false;
    if (isAppStoreLink(el)) return true;
    var href = el.getAttribute("href") || "";
    if (/^(mailto:|tel:)/.test(href)) return false;
    var label = (el.textContent || "").trim();
    return CTA_RE.test(label);
  }

  function send(eventName, payload) {
    if (!window.umami || typeof window.umami.track !== "function") return;
    try {
      window.umami.track(eventName, payload || {});
    } catch (e) {
      /* analytics must never break the page */
    }
  }

  function describe(el) {
    var label = (el.textContent || "").trim().replace(/\s+/g, " ");
    if (label.length > 60) label = label.slice(0, 60);
    return label;
  }

  function trackClicks() {
    document.addEventListener("click", function (event) {
      var node = event.target;
      // Walk up to the nearest anchor: the click may land on a <span> icon
      // inside the link.
      while (node && node !== document.body) {
        if (node.tagName === "A") {
          var path = window.location.pathname;
          if (isAppStoreLink(node)) {
            send("app_store_click", {
              path: path,
              label: describe(node),
              referrer: document.referrer ? document.referrer.split("?")[0] : ""
            });
          } else if (isCtaLink(node)) {
            send("cta_clicked", {
              path: path,
              label: describe(node),
              href: node.getAttribute("href") || ""
            });
          }
          return;
        }
        node = node.parentNode;
      }
    }, true);
  }

  function init() {
    trackClicks();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
