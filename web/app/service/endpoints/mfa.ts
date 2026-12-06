import { bff } from "./api";

export type MfaSetup = {
  secret: string;
  otpauth_uri: string;
};

export const MfaApi = {
  setup: async () => {
    const { data } = await bff.post<MfaSetup>("/v1/me/mfa/setup");
    return data;
  },
  confirm: async (code: string) => {
    const { data } = await bff.post<{ recovery_codes: string[] }>(
      "/v1/me/mfa/confirm",
      { code },
    );
    return data.recovery_codes;
  },
  disable: async (code: string) => {
    await bff.delete("/v1/me/mfa", { data: { code } });
  },
};
