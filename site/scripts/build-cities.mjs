#!/usr/bin/env node
/**
 * Builds src/data/rj-cities.json: every municipality of Rio de Janeiro state
 * with its IBGE region and the driving distance to the clinic.
 *
 * Sources (all public, no key):
 * - IBGE localidades API: names, IBGE codes, meso- and microregions
 * - Wikidata: coordinates of each municipality seat, by IBGE code (P1585)
 * - OpenStreetMap Nominatim: fallback when Wikidata has no coordinates
 * - OSRM demo server: driving distance, free-flow duration, main roads
 *
 * Nominatim and OSRM ask for at most one request per second, so a full run
 * takes about four minutes. Re-run only when the clinic moves or IBGE changes.
 *
 * Usage: npm run data:cities
 */
import { writeFile } from "node:fs/promises";

const CLINIC = { lat: -22.5472724, lon: -42.9837569 };
const UA = "megavetpet-site-build/1.0";
const OUT = new URL("../src/data/rj-cities.json", import.meta.url);

// Rio de Janeiro state bounds, to reject geocoder hits in other states.
const BOUNDS = { latMin: -23.4, latMax: -20.7, lonMin: -44.9, lonMax: -40.9 };

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

export function slugify(name) {
  return name
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "");
}

async function getJson(url) {
  for (let attempt = 1; attempt <= 4; attempt += 1) {
    try {
      const res = await fetch(url, { headers: { "User-Agent": UA, Accept: "application/json" } });
      if (res.status === 429 || res.status >= 500) throw new Error(`HTTP ${res.status}`);
      if (!res.ok) throw new Error(`HTTP ${res.status} for ${url}`);
      return await res.json();
    } catch (error) {
      if (attempt === 4) throw error;
      await sleep(2000 * attempt);
    }
  }
  throw new Error("unreachable");
}

function inState({ lat, lon }) {
  return (
    lat >= BOUNDS.latMin && lat <= BOUNDS.latMax && lon >= BOUNDS.lonMin && lon <= BOUNDS.lonMax
  );
}

/** Seat coordinates by IBGE code. Geocoders return the territory centroid instead. */
async function seatsFromWikidata() {
  const query =
    'SELECT ?ibge ?coord WHERE { ?m wdt:P1585 ?ibge . FILTER(STRSTARTS(?ibge, "33")) ?m wdt:P625 ?coord . }';
  const data = await getJson(
    `https://query.wikidata.org/sparql?format=json&query=${encodeURIComponent(query)}`,
  );
  const seats = new Map();
  for (const row of data.results.bindings) {
    const match = /Point\(([-\d.]+) ([-\d.]+)\)/.exec(row.coord.value);
    if (!match) continue;
    const point = { lon: Number(match[1]), lat: Number(match[2]) };
    if (inState(point)) seats.set(Number(row.ibge.value), point);
  }
  return seats;
}

async function geocode(name) {
  const params = new URLSearchParams({
    city: name,
    state: "Rio de Janeiro",
    country: "Brasil",
    format: "jsonv2",
    limit: "5",
  });
  const hits = await getJson(`https://nominatim.openstreetmap.org/search?${params}`);
  const points = hits
    .map((hit) => ({ lat: Number(hit.lat), lon: Number(hit.lon), type: hit.addresstype }))
    .filter(inState);
  const best = points.find((p) => ["city", "town", "municipality"].includes(p.type)) ?? points[0];
  if (!best) throw new Error(`No coordinates in RJ for ${name}`);
  return { lat: best.lat, lon: best.lon };
}

/** Main roads by distance driven, e.g. ["BR-116", "RJ-122"]. */
function mainRoads(steps) {
  const byRef = new Map();
  for (const step of steps) {
    const ref = (step.ref || "").split(";")[0].trim();
    if (!/^(BR|RJ|MG|SP|ES)-\d+/.test(ref)) continue;
    byRef.set(ref, (byRef.get(ref) ?? 0) + step.distance);
  }
  return [...byRef.entries()]
    .filter(([, meters]) => meters >= 3000)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 3)
    .map(([ref]) => ref);
}

async function route(from) {
  const coords = `${from.lon},${from.lat};${CLINIC.lon},${CLINIC.lat}`;
  const data = await getJson(
    `https://router.project-osrm.org/route/v1/driving/${coords}?overview=false&steps=true`,
  );
  const best = data.routes?.[0];
  if (!best) throw new Error("OSRM returned no route");
  const steps = best.legs.flatMap((leg) => leg.steps);
  return {
    km: Math.round(best.distance / 1000),
    minutes: Math.round(best.duration / 60),
    roads: mainRoads(steps),
  };
}

async function main() {
  const municipios = await getJson(
    "https://servicodados.ibge.gov.br/api/v1/localidades/estados/33/municipios",
  );
  const seats = await seatsFromWikidata();
  const cities = [];
  for (const m of municipios) {
    const micro = m.microrregiao;
    let point = seats.get(m.id);
    if (!point) {
      point = await geocode(m.nome);
      await sleep(1100);
    }
    const trip = await route(point);
    await sleep(1100);
    cities.push({
      ibge: m.id,
      name: m.nome,
      slug: slugify(m.nome),
      region: micro?.mesorregiao?.nome ?? "",
      subregion: micro?.nome ?? "",
      lat: Number(point.lat.toFixed(5)),
      lon: Number(point.lon.toFixed(5)),
      ...trip,
    });
    console.log(`${cities.length}/${municipios.length} ${m.nome}: ${trip.km} km, ${trip.minutes} min`);
  }
  cities.sort((a, b) => a.name.localeCompare(b.name, "pt-BR"));
  await writeFile(OUT, `${JSON.stringify(cities, null, 2)}\n`);
  console.log(`Wrote ${cities.length} cities to ${OUT.pathname}`);
}

if (import.meta.url === `file://${process.argv[1]}`) {
  main().catch((error) => {
    console.error(error);
    process.exit(1);
  });
}
