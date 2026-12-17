import { describe, expect, it } from "vitest";

import {
  cities,
  cityBySlug,
  cityPageCopy,
  citiesByRegion,
  de,
  formatDuration,
  matrixServices,
  nearestCities,
  roadsPhrase,
  serviceCityCopy,
  serviceLinkFor,
  servicesFor,
  tier,
  type City,
} from "./cities";
import { serviceBySlug, services } from "./services";

const city = (slug: string): City => {
  const found = cityBySlug(slug);
  if (!found) throw new Error(`missing city ${slug}`);
  return found;
};

describe("rj-cities.json", () => {
  it("covers all 92 municipalities of Rio de Janeiro state with unique slugs", () => {
    expect(cities).toHaveLength(92);
    expect(new Set(cities.map((c) => c.slug)).size).toBe(92);
    expect(new Set(cities.map((c) => c.ibge)).size).toBe(92);
  });

  it("has a positive route and a region for every city", () => {
    for (const c of cities) {
      expect(c.km, c.name).toBeGreaterThan(0);
      expect(c.minutes, c.name).toBeGreaterThan(0);
      expect(c.region, c.name).not.toBe("");
      expect(c.slug, c.name).toMatch(/^[a-z0-9]+(-[a-z0-9]+)*$/);
    }
  });

  it("measures from the municipality seat, not the territory centroid", () => {
    // Teresópolis seat is ~25 km up the serra; its rural centroid gave 51 km.
    expect(city("teresopolis").km).toBeLessThan(40);
    expect(city("mage").minutes).toBeLessThan(30);
  });
});

describe("tier", () => {
  it("keeps Guapimirim as home and sorts the rest by driving time", () => {
    expect(tier(city("guapimirim"))).toBe("home");
    expect(tier(city("mage"))).toBe("near");
    expect(tier(city("petropolis"))).toBe("regional");
    expect(tier(city("sao-pedro-da-aldeia"))).toBe("far");
  });
});

describe("wording helpers", () => {
  it("uses the article only for the capital", () => {
    expect(de(city("rio-de-janeiro"))).toBe("do Rio de Janeiro");
    expect(de(city("teresopolis"))).toBe("de Teresópolis");
  });

  it("rounds durations to five minutes", () => {
    expect(formatDuration(17)).toBe("15 min");
    expect(formatDuration(61)).toBe("1h");
    expect(formatDuration(126)).toBe("2h05");
  });

  it("names at most two roads", () => {
    expect(roadsPhrase({ roads: ["BR-116", "RJ-122", "BR-040"] })).toBe(" pela BR-116 e pela RJ-122");
    expect(roadsPhrase({ roads: [] })).toBe("");
  });
});

describe("cityPageCopy", () => {
  it("targets 'veterinário <cidade>' in the title of every city page", () => {
    for (const c of cities) {
      const { title } = cityPageCopy(c);
      expect(title).toContain("Veterinário");
      expect(title).toContain(c.name);
    }
  });

  it("never claims the clinic is inside a city other than Guapimirim", () => {
    for (const c of cities.filter((item) => item.slug !== "guapimirim")) {
      const copy = cityPageCopy(c);
      expect(copy.h1).not.toContain(`em ${c.name}`);
      expect(copy.lede).toContain("Guapimirim");
      expect(copy.lede).toContain(`${c.km} km`);
    }
  });

  it("tells far-away tutors to use local emergency care", () => {
    const copy = cityPageCopy(city("campos-dos-goytacazes"));
    expect(copy.tierText.join(" ")).toMatch(/emergência.*Campos dos Goytacazes/);
  });

  it("prefills WhatsApp with the tutor's city", () => {
    expect(cityPageCopy(city("teresopolis")).whatsappText).toContain("Sou de Teresópolis");
  });

  it("gives each city a different description", () => {
    const descriptions = new Set(cities.map((c) => cityPageCopy(c).description));
    expect(descriptions.size).toBe(cities.length);
  });
});

describe("service × city pages", () => {
  it("skip the consultation, whose city page is the city page itself", () => {
    expect(matrixServices.map((s) => s.slug)).not.toContain("consulta-veterinaria");
    expect(matrixServices).toHaveLength(services.length - 2);
  });

  it("keep home visits out of the matrix and off pages of other cities", () => {
    expect(matrixServices.map((s) => s.slug)).not.toContain("atendimento-domiciliar");
    const slugs = (slug: string) => servicesFor(city(slug)).map((s) => s.slug);
    expect(slugs("guapimirim")).toContain("atendimento-domiciliar");
    expect(slugs("mage")).not.toContain("atendimento-domiciliar");
    expect(slugs("campos-dos-goytacazes")).not.toContain("atendimento-domiciliar");
  });

  it("link from a city to the matrix page, and fall back for consultation", () => {
    const castracao = serviceBySlug("castracao");
    const consulta = serviceBySlug("consulta-veterinaria");
    if (!castracao || !consulta) throw new Error("missing service");
    expect(serviceLinkFor(castracao, city("teresopolis"))).toBe("/servicos/castracao/teresopolis/");
    expect(serviceLinkFor(consulta, city("teresopolis"))).toBe("/servicos/consulta-veterinaria/");
  });

  it("put the service and the city in the title", () => {
    const castracao = serviceBySlug("castracao");
    if (!castracao) throw new Error("missing service");
    expect(serviceCityCopy(castracao, city("petropolis")).title).toBe(
      "Castração Petrópolis – RJ | Mega Vet e Pet",
    );
  });
});

describe("services", () => {
  it("have unique slugs and a WhatsApp message each", () => {
    expect(new Set(services.map((s) => s.slug)).size).toBe(services.length);
    for (const s of services) {
      expect(s.whatsappText).toMatch(/^Olá! /);
      expect(s.bullets.length).toBeGreaterThan(0);
    }
  });
});

describe("navigation helpers", () => {
  it("lists the nearest cities without the city itself", () => {
    const near = nearestCities(city("guapimirim"), 5);
    expect(near).toHaveLength(5);
    expect(near.map((c) => c.slug)).not.toContain("guapimirim");
    expect(near.map((c) => c.slug)).toContain("mage");
  });

  it("groups every city into a mesorregião", () => {
    const total = citiesByRegion().reduce((sum, group) => sum + group.cities.length, 0);
    expect(total).toBe(92);
  });
});
