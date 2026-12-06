import { describe, expect, it } from "vitest";

import {
  assertAbsoluteHttpUrl,
  contactCtas,
  siteConfig,
  whatsappLink,
} from "./site";

describe("siteConfig", () => {
  it("openingSoon is true with Em breve label", () => {
    expect(siteConfig.openingSoon).toBe(true);
    expect(siteConfig.openingSoonLabel).toBe("Em breve");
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
