import { bff } from "./api";
import { Page } from "./groups";

export type Staff = {
  id: number;
  email: string;
  name: string;
  group: { id: number; name: string };
  is_active: boolean;
  mfa_enabled: boolean;
  created_at: string;
};

export type StaffInput = {
  email: string;
  name: string;
  group_id: number;
};

export const StaffApi = {
  list: async () => {
    const { data } = await bff.get<Page<Staff>>("/v1/staff", {
      params: { limit: 100 },
    });
    return data.results;
  },
  get: async (id: number) => {
    const { data } = await bff.get<Staff>(`/v1/staff/${id}`);
    return data;
  },
  create: async (body: StaffInput) => {
    const { data } = await bff.post<Staff>("/v1/staff", body);
    return data;
  },
  changeGroup: async ({ id, group_id }: { id: number; group_id: number }) => {
    const { data } = await bff.patch<Staff>(`/v1/staff/${id}`, { group_id });
    return data;
  },
  resendActivation: async (id: number) => {
    await bff.post(`/v1/staff/${id}/resend-activation`);
  },
  clearMfa: async (id: number) => {
    await bff.delete(`/v1/staff/${id}/mfa`);
  },
  deactivate: async (id: number) => {
    await bff.delete(`/v1/staff/${id}`);
  },
  activate: async (id: number) => {
    await bff.patch(`/v1/staff/${id}/activate`);
  },
};
