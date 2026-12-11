import { bff } from "./api";
import { Page } from "./groups";

export type CrmClient = {
  id: number;
  name: string;
  phone: string;
  origin_id: number | null;
  origin_name: string | null;
  is_archived: boolean;
};

export type Origin = {
  id: number;
  name: string;
};

export const CrmApi = {
  labels: async () => {
    const { data } = await bff.get<string[]>("/v1/crm/lifecycle-labels");
    return data;
  },
  listClients: async (lifecycle: string, originId?: number) => {
    const { data } = await bff.get<Page<CrmClient>>("/v1/crm/clients/", {
      params: {
        lifecycle,
        limit: 100,
        ...(originId === undefined ? {} : { origin_id: originId }),
      },
    });
    return data;
  },
  listOrigins: async () => {
    const { data } = await bff.get<Page<Origin>>("/v1/crm/origins/", {
      params: { limit: 100 },
    });
    return data.results;
  },
  createOrigin: async (name: string) => {
    const { data } = await bff.post<Origin>("/v1/crm/origins/", { name });
    return data;
  },
  renameOrigin: async (id: number, name: string) => {
    const { data } = await bff.patch<Origin>(`/v1/crm/origins/${id}`, { name });
    return data;
  },
  deleteOrigin: async (id: number) => {
    await bff.delete(`/v1/crm/origins/${id}`);
  },
};
