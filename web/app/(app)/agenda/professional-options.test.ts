import assert from "node:assert/strict";
import { describe, it } from "node:test";
import {
  displayedProfessionalValue,
  professionalOptions,
} from "./professional-options.ts";

describe("saved professional selection", () => {
  it("does not leave the selection empty when the appointment has a professional missing from the first staff page", () => {
    const firstPage = [{ id: 1, name: "Admin Mega Vet" }];
    const saved = { id: 1673, name: "Test Staff" };
    const options = professionalOptions(firstPage, saved);
    const selected = displayedProfessionalValue(String(saved.id), options);
    assert.notEqual(selected, "");
    assert.equal(selected, String(saved.id));
  });

  it("keeps a professional who is already on the page without duplicating them", () => {
    const saved = { id: 1, name: "Admin Mega Vet" };
    const options = professionalOptions([saved], saved);
    assert.equal(options.length, 1);
    assert.equal(displayedProfessionalValue(String(saved.id), options), String(saved.id));
  });
});
