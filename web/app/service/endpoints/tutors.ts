import { bff } from "./api";
import { Page } from "./groups";

export type Tutor = {
  id: number;
  name: string;
  phone: string;
  email: string | null;
  notes: string | null;
  is_active: boolean;
  created_at: string;
};

export type TutorInput = {
  name: string;
  phone: string;
  email?: string | null;
  notes?: string | null;
};

export const TutorsApi = {
  list: async (q?: string) => {
    const { data } = await bff.get<Page<Tutor>>("/v1/tutors", {
      params: { limit: 100, ...(q ? { q } : {}) },
    });
    return data.results;
  },
  get: async (id: number) => {
    const { data } = await bff.get<Tutor>(`/v1/tutors/${id}`);
    return data;
  },
  create: async (body: TutorInput) => {
    const { data } = await bff.post<Tutor>("/v1/tutors", body);
    return data;
  },
  update: async ({ id, ...body }: TutorInput & { id: number }) => {
    const { data } = await bff.patch<Tutor>(`/v1/tutors/${id}`, body);
    return data;
  },
  deactivate: async (id: number) => {
    const { data } = await bff.delete<Tutor>(`/v1/tutors/${id}`);
    return data;
  },
  activate: async (id: number) => {
    const { data } = await bff.patch<Tutor>(`/v1/tutors/${id}/activate`);
    return data;
  },
};
