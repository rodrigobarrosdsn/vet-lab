/**
 * Google Analytics 4 for the public site.
 *
 * Nothing loads until the visitor accepts the cookie notice. The measurement id
 * comes from PUBLIC_GA_MEASUREMENT_ID at build time; without it the site ships
 * no notice and no tag.
 */

export const CONSENT_STORAGE_KEY = "megavetpet:analytics-consent";

export type ConsentChoice = "granted" | "denied";

export type ContactEvent = "whatsapp_click" | "instagram_click" | "phone_click";

const MEASUREMENT_ID = /^G-[A-Z0-9]{4,}$/;

const WHATSAPP_HOSTS = new Set(["wa.me", "api.whatsapp.com", "web.whatsapp.com"]);

export function normalizeMeasurementId(value: unknown): string | null {
  if (typeof value !== "string") return null;
  const id = value.trim().toUpperCase();
  return MEASUREMENT_ID.test(id) ? id : null;
}

export function parseConsent(value: string | null | undefined): ConsentChoice | null {
  return value === "granted" || value === "denied" ? value : null;
}

/** Which contact click a link counts as, or null when it is not a contact link. */
export function contactEventFor(href: string): ContactEvent | null {
  let url: URL;
  try {
    url = new URL(href, "https://megavetpet.com.br/");
  } catch {
    return null;
  }
  if (url.protocol === "tel:") return "phone_click";
  if (url.protocol !== "https:" && url.protocol !== "http:") return null;
  const host = url.hostname.replace(/^www\./, "");
  if (WHATSAPP_HOSTS.has(host)) return "whatsapp_click";
  if (host === "instagram.com") return "instagram_click";
  return null;
}
