import { api, bff } from "./api";

export type LoginRequest = {
  tenant_slug: string;
  email: string;
  password: string;
};

export type SessionResult = {
  mfa_required: boolean;
  mfa_token?: string;
};

export type SetPasswordRequest = {
  token: string;
  new_password: string;
};

export type Me = {
  id: number;
  tenant_id: number;
  email: string;
  name: string;
  group: { id: number; name: string };
  mfa_enabled: boolean;
  scopes: string[];
};

export const AuthApi = {
  login: async (body: LoginRequest) => {
    const { data } = await bff.post<SessionResult>("/session", body);
    return data;
  },
  mfa: async (body: { mfa_token: string; code: string }) => {
    const { data } = await bff.post<SessionResult>("/session/mfa", body);
    return data;
  },
  logout: async () => {
    await bff.delete("/session");
  },
  forgotPassword: async (body: { tenant_slug: string; email: string }) => {
    const { data } = await api.post<{ detail: string }>(
      "/v1/auth/forgot-password",
      body,
    );
    return data;
  },
  resetPassword: async (body: SetPasswordRequest) => {
    await api.post("/v1/auth/reset-password", body);
  },
  activate: async (body: SetPasswordRequest) => {
    await api.post("/v1/auth/activate", body);
  },
  me: async () => {
    const { data } = await bff.get<Me>("/v1/me");
    return data;
  },
};
