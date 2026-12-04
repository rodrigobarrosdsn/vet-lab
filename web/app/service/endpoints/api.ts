import axios, { AxiosError } from "axios";
import { toast } from "sonner";

// The browser only ever talks to this Next.js server. next.config.ts rewrites
// /api/* to the FastAPI service, so there is no CORS to configure.
export const api = axios.create({
  baseURL: "/api",
});

type ValidationError = {
  loc: (string | number)[];
  msg: string;
};

type FastApiError = {
  detail?: string | ValidationError[];
};

// FastAPI sends `detail` as a string for HTTPException and as a list of
// field errors for 422 validation failures.
export function errorMessage(error: AxiosError<FastApiError>): string {
  const detail = error.response?.data?.detail;

  if (typeof detail === "string") {
    return detail;
  }
  if (Array.isArray(detail) && detail.length > 0) {
    return detail
      .map(({ loc, msg }) => `${loc.slice(1).join(".")}: ${msg}`)
      .join("; ");
  }
  return error.message;
}

api.interceptors.response.use(
  (response) => response,
  (error: AxiosError<FastApiError>) => {
    toast.error(`Erro: ${errorMessage(error)}`);
    return Promise.reject(error);
  },
);
