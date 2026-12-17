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
      "Rua Olímpio Pereira, 181 — casa 01, Parada Modelo, Guapimirim - RJ, 25943-563",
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

  it("team lists the three partners by full name", () => {
    const names = siteConfig.team.map((member) => member.name);
    expect(names).toEqual(["Blenda Oliveira", "Caroline Freitas", "Julia Muniz"]);
  });

  it("shows the CRMV the clinic published for each practicing vet", () => {
    const credentials = Object.fromEntries(
      siteConfig.team.map((member) => [member.name, member.credential]),
    );
    expect(credentials["Blenda Oliveira"]).toContain("CRMV-RJ 18634");
    expect(credentials["Caroline Freitas"]).toContain("CRMV-RJ 15089");
  });

  it("uses the vet title only next to a CRMV number", () => {
    for (const member of siteConfig.team) {
      if (/veterinári/i.test(member.credential)) {
        expect(member.credential, member.name).toMatch(/CRMV-RJ \d+/);
      }
    }
  });

  it("says emergencies are seen only in opening hours, not 24 hours", () => {
    const emergency = siteConfig.faqs.find((faq) => /emergência/i.test(faq.question));
    expect(emergency?.answer).toContain("não é 24 horas");
  });

  it("does not take infectious cases into the ward without isolation", () => {
    const answers = siteConfig.faqs.map((faq) => faq.answer).join(" ");
    expect(answers).toContain("não tem isolamento");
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
