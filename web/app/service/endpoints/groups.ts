import { bff } from "./api";

export type Permission = {
  id: number;
  name: string;
  description: string;
};

export type Group = {
  id: number;
  name: string;
  permissions: Permission[];
};

export type Page<T> = {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
};

export type GroupInput = {
  name: string;
  permission_ids: number[];
};

export const PermissionsApi = {
  list: async () => {
    const { data } = await bff.get<Page<Permission>>("/v1/permissions", {
      params: { limit: 100 },
    });
    return data.results;
  },
};

export const GroupsApi = {
  list: async () => {
    const { data } = await bff.get<Page<Group>>("/v1/groups", {
      params: { limit: 100 },
    });
    return data.results;
  },
  create: async (body: GroupInput) => {
    const { data } = await bff.post<Group>("/v1/groups", body);
    return data;
  },
  update: async ({ id, ...body }: GroupInput & { id: number }) => {
    const { data } = await bff.patch<Group>(`/v1/groups/${id}`, body);
    return data;
  },
  remove: async (id: number) => {
    await bff.delete(`/v1/groups/${id}`);
  },
};
