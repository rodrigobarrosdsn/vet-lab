import { describe, expect, it } from "vitest";

import { contactEventFor, normalizeMeasurementId, parseConsent } from "./analytics";

describe("normalizeMeasurementId", () => {
  it("accepts a GA4 id and trims it", () => {
    expect(normalizeMeasurementId(" G-AB12CD34EF ")).toBe("G-AB12CD34EF");
  });

  it("uppercases a pasted lowercase id", () => {
    expect(normalizeMeasurementId("g-ab12cd34ef")).toBe("G-AB12CD34EF");
  });

  it("rejects missing, empty and non-GA4 values", () => {
    expect(normalizeMeasurementId(undefined)).toBeNull();
    expect(normalizeMeasurementId("")).toBeNull();
    expect(normalizeMeasurementId("UA-12345-1")).toBeNull();
    expect(normalizeMeasurementId("G-XXXX\"><script>")).toBeNull();
  });
});

describe("parseConsent", () => {
  it("keeps only the two stored choices", () => {
    expect(parseConsent("granted")).toBe("granted");
    expect(parseConsent("denied")).toBe("denied");
    expect(parseConsent("yes")).toBeNull();
    expect(parseConsent(null)).toBeNull();
  });
});

describe("contactEventFor", () => {
  it("counts every WhatsApp link the site uses", () => {
    expect(contactEventFor("https://wa.me/5521985115209")).toBe("whatsapp_click");
    expect(
      contactEventFor("https://wa.me/5521985115209?text=Ol%C3%A1%21%20Vim%20pelo%20site"),
    ).toBe("whatsapp_click");
    expect(contactEventFor("https://api.whatsapp.com/send?phone=5521985115209")).toBe(
      "whatsapp_click",
    );
  });

  it("counts the Instagram profile with or without www", () => {
    expect(contactEventFor("https://www.instagram.com/megavetpet/")).toBe("instagram_click");
    expect(contactEventFor("https://instagram.com/megavetpet")).toBe("instagram_click");
  });

  it("counts phone links", () => {
    expect(contactEventFor("tel:+5521985115209")).toBe("phone_click");
  });

  it("ignores section anchors, blog links and look-alike hosts", () => {
    expect(contactEventFor("/#servicos")).toBeNull();
    expect(contactEventFor("/blog/")).toBeNull();
    expect(contactEventFor("mailto:contato@example.com")).toBeNull();
    expect(contactEventFor("https://wa.me.example.com/x")).toBeNull();
    expect(contactEventFor("https://notinstagram.com/megavetpet")).toBeNull();
  });
});
