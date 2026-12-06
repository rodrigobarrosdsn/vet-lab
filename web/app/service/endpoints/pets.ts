import { bff } from "./api";
import { Page } from "./groups";

export type PetSpecies = "dog" | "cat" | "other";
export type PetSex = "male" | "female" | "unknown";

export type Pet = {
  id: number;
  tutor_id: number;
  name: string;
  species: PetSpecies;
  breed: string | null;
  sex: PetSex | null;
  birthdate: string | null;
  notes: string | null;
  is_active: boolean;
  created_at: string;
};

export type PetInput = {
  name: string;
  species: PetSpecies;
  breed?: string | null;
  sex?: PetSex | null;
  birthdate?: string | null;
  notes?: string | null;
};

export const PetsApi = {
  list: async (tutorId: number) => {
    const { data } = await bff.get<Page<Pet>>("/v1/pets", {
      params: { tutor_id: tutorId, limit: 100 },
    });
    return data.results;
  },
  get: async (id: number) => {
    const { data } = await bff.get<Pet>(`/v1/pets/${id}`);
    return data;
  },
  create: async (body: PetInput & { tutor_id: number }) => {
    const { data } = await bff.post<Pet>("/v1/pets", body);
    return data;
  },
  update: async ({ id, ...body }: PetInput & { id: number }) => {
    const { data } = await bff.patch<Pet>(`/v1/pets/${id}`, body);
    return data;
  },
  deactivate: async (id: number) => {
    const { data } = await bff.delete<Pet>(`/v1/pets/${id}`);
    return data;
  },
  activate: async (id: number) => {
    const { data } = await bff.patch<Pet>(`/v1/pets/${id}/activate`);
    return data;
  },
};
