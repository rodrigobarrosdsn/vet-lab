export type NamedId = {
  id: number;
  name: string;
};

export function professionalOptions<T extends NamedId>(
  listed: readonly T[],
  saved: T | null,
): T[] {
  if (saved === null || listed.some((person) => person.id === saved.id)) {
    return [...listed];
  }
  return [saved, ...listed];
}

export function displayedProfessionalValue(
  professionalId: string,
  options: readonly { id: number }[],
): string {
  if (professionalId === "") return "";
  return options.some((person) => String(person.id) === professionalId)
    ? professionalId
    : "";
}
