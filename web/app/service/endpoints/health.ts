import { api } from "./api";

export type HealthResponse = {
  status: string;
};

export const HealthApi = {
  get: async () => {
    const { data } = await api.get<HealthResponse>("/health");
    return data;
  },
};
