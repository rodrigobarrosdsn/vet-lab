import { describe, expect, it } from "vitest";

import {
  assertAbsoluteHttpUrl,
  contactCtas,
  hoursRange,
  mapsDirectionsUrl,
  mapsEmbedUrl,
  postalAddress,
  siteConfig,
  whatsappLink,
} from "./site";

describe("siteConfig", () => {
  it("records the opening day and the published address", () => {
    expect(siteConfig.openedOn).toBe("2026-12-14");
    expect(postalAddress()).toBe(
      "Rua Olímpio Pereira, 181 — casa 1, Parada Modelo, Guapimirim - RJ, 25943-563",
    );
  });

  it("publishes weekday and saturday hours", () => {
    const hours = siteConfig.openingHours.map(
      (item) => `${item.label}: ${hoursRange(item)}`,
    );
    expect(hours).toEqual(["Segunda a sexta: 8h às 18h", "Sábado: 9h às 16h"]);
  });

  it("no faq still says the clinic has not opened", () => {
    for (const faq of siteConfig.faqs) {
      expect(`${faq.question} ${faq.answer}`).not.toMatch(/ainda não|abertura|em breve/i);
    }
  });

  it("instagramUrl is the megavetpet profile", () => {
    expect(siteConfig.instagramUrl).toBe(
      "https://www.instagram.com/megavetpet/",
    );
  });

  it("city Guapimirim present for contact", () => {
    expect(siteConfig.city).toBe("Guapimirim");
  });

  it("services has at least 3 entries", () => {
    expect(siteConfig.services.length).toBeGreaterThanOrEqual(3);
  });

  it("team includes Carol Blenda Julia", () => {
    const names = siteConfig.team.map((member) => member.name);
    expect(names).toEqual(expect.arrayContaining(["Carol", "Blenda", "Julia"]));
  });

  it("services blurbs are non-empty strings", () => {
    for (const service of siteConfig.services) {
      expect(service.blurb.trim().length).toBeGreaterThan(0);
    }
  });

  it("faqs has at least 4 entries", () => {
    expect(siteConfig.faqs.length).toBeGreaterThanOrEqual(4);
  });
});

describe("contactCtas", () => {
  it("includes WhatsApp when whatsappUrl set", () => {
    const ctas = contactCtas({
      instagramUrl: siteConfig.instagramUrl,
      whatsappUrl: "https://wa.me/5521985115209",
    });
    expect(ctas.some((cta) => cta.label === "WhatsApp")).toBe(true);
    expect(ctas.find((cta) => cta.label === "WhatsApp")?.href).toBe(
      "https://wa.me/5521985115209",
    );
  });

  it("omits WhatsApp when whatsappUrl null", () => {
    const ctas = contactCtas({
      instagramUrl: siteConfig.instagramUrl,
      whatsappUrl: null,
    });
    expect(ctas.some((cta) => cta.label === "WhatsApp")).toBe(false);
    expect(ctas.some((cta) => cta.label === "Instagram")).toBe(true);
  });
});

describe("google maps links", () => {
  it("embeds the street address without the unit", () => {
    const url = new URL(mapsEmbedUrl());
    expect(url.origin).toBe("https://maps.google.com");
    expect(url.searchParams.get("output")).toBe("embed");
    expect(url.searchParams.get("q")).toBe(
      "Rua Olímpio Pereira, 181, Guapimirim - RJ, 25943-563",
    );
  });

  it("opens directions to the same place", () => {
    const url = new URL(mapsDirectionsUrl());
    expect(url.searchParams.get("api")).toBe("1");
    expect(url.searchParams.get("destination")).toBe(
      new URL(mapsEmbedUrl()).searchParams.get("q"),
    );
  });
});

describe("hoursRange", () => {
  it("keeps minutes only when they are not zero", () => {
    expect(hoursRange({ opens: "08:30", closes: "12:00" })).toBe("8h30 às 12h");
  });
});

describe("assertAbsoluteHttpUrl", () => {
  it("rejects non-http values", () => {
    expect(() => assertAbsoluteHttpUrl("javascript:alert(1)")).toThrow(/http/);
    expect(() => assertAbsoluteHttpUrl("not-a-url")).toThrow(/Invalid URL/);
  });
});

describe("whatsappLink", () => {
  it("adds prefilled text when base url exists", () => {
    const href = whatsappLink("Olá Mega Vet");
    expect(href).toContain("wa.me/5521985115209");
    expect(href).toContain("text=");
  });
});
