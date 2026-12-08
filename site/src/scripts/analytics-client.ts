import {
  CONSENT_STORAGE_KEY,
  contactEventFor,
  normalizeMeasurementId,
  parseConsent,
  type ConsentChoice,
} from "../lib/analytics";

type Gtag = (...args: unknown[]) => void;

declare global {
  interface Window {
    dataLayer?: unknown[];
    gtag?: Gtag;
    [disableKey: `ga-disable-${string}`]: boolean | undefined;
  }
}

let measuring = false;

function readChoice(): ConsentChoice | null {
  try {
    return parseConsent(localStorage.getItem(CONSENT_STORAGE_KEY));
  } catch {
    return null;
  }
}

function saveChoice(choice: ConsentChoice): void {
  try {
    localStorage.setItem(CONSENT_STORAGE_KEY, choice);
  } catch {
    // Private mode: the choice lasts for this page only.
  }
}

function loadGoogleAnalytics(id: string): void {
  measuring = true;
  window[`ga-disable-${id}`] = false;
  if (window.gtag) {
    window.gtag("consent", "update", { analytics_storage: "granted" });
    return;
  }
  window.dataLayer = window.dataLayer ?? [];
  window.gtag = function gtag() {
    // gtag.js reads the arguments object itself, not a copied array.
    // eslint-disable-next-line prefer-rest-params
    window.dataLayer!.push(arguments);
  };
  window.gtag("consent", "default", {
    analytics_storage: "granted",
    ad_storage: "denied",
    ad_user_data: "denied",
    ad_personalization: "denied",
  });
  window.gtag("js", new Date());
  window.gtag("config", id, {
    allow_google_signals: false,
    allow_ad_personalization_signals: false,
  });
  const script = document.createElement("script");
  script.async = true;
  script.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(id)}`;
  document.head.appendChild(script);
}

function stopGoogleAnalytics(id: string): void {
  measuring = false;
  window[`ga-disable-${id}`] = true;
  window.gtag?.("consent", "update", { analytics_storage: "denied" });
  const domain = location.hostname.replace(/^www\./, "");
  for (const pair of document.cookie.split(";")) {
    const name = pair.split("=")[0]?.trim();
    if (!name || !name.startsWith("_ga")) continue;
    document.cookie = `${name}=; Max-Age=0; path=/`;
    document.cookie = `${name}=; Max-Age=0; path=/; domain=.${domain}`;
  }
}

function trackContactClicks(): void {
  document.addEventListener(
    "click",
    (event) => {
      if (!measuring || !window.gtag) return;
      const target = event.target;
      if (!(target instanceof Element)) return;
      const link = target.closest("a[href]");
      if (!link) return;
      const name = contactEventFor(link.getAttribute("href") ?? "");
      if (!name) return;
      const place = link.closest<HTMLElement>("[data-cta], [id]");
      window.gtag("event", name, {
        cta_section: place?.dataset.cta ?? (place?.id || "pagina"),
      });
    },
    { capture: true },
  );
}

export function initAnalytics(): void {
  const banner = document.querySelector<HTMLElement>("[data-consent-banner]");
  const id = normalizeMeasurementId(banner?.dataset.measurementId);
  if (!banner || !id) return;

  const accept = (): void => {
    saveChoice("granted");
    banner.hidden = true;
    loadGoogleAnalytics(id);
  };
  const decline = (): void => {
    saveChoice("denied");
    banner.hidden = true;
    stopGoogleAnalytics(id);
  };

  banner.querySelector("[data-consent-accept]")?.addEventListener("click", accept);
  banner.querySelector("[data-consent-decline]")?.addEventListener("click", decline);
  for (const opener of document.querySelectorAll<HTMLElement>("[data-consent-open]")) {
    opener.hidden = false;
    opener.addEventListener("click", () => {
      banner.hidden = false;
    });
  }

  trackContactClicks();

  const choice = readChoice();
  if (choice === "granted") loadGoogleAnalytics(id);
  else if (choice === null) banner.hidden = false;
}
