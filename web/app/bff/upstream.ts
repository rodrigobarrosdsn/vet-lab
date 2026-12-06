import { NextResponse } from "next/server";

// Server-side only: route handlers under /bff talk to FastAPI directly and keep the
// access token in an httpOnly cookie, so page scripts never see it.
export const API_URL = process.env.API_URL ?? "http://localhost:8000";
export const ACCESS_COOKIE = "vetlab_access";

export type LoginResult = {
  access_token?: string;
  expires_in?: number;
  mfa_required?: boolean;
  mfa_token?: string;
};

export async function postUpstream(path: string, body: unknown): Promise<Response> {
  return fetch(`${API_URL}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    cache: "no-store",
  });
}

// Turns an API login answer into the browser's answer: the access token goes into the
// cookie, only `mfa_required` / `mfa_token` reach the page.
export async function sessionResponse(upstream: Response): Promise<NextResponse> {
  const data: unknown = await upstream.json().catch(() => ({}));
  if (!upstream.ok) {
    return NextResponse.json(data, { status: upstream.status });
  }
  const result = data as LoginResult;
  if (!result.access_token) {
    return NextResponse.json({
      mfa_required: Boolean(result.mfa_required),
      mfa_token: result.mfa_token,
    });
  }
  const response = NextResponse.json({ mfa_required: false });
  response.cookies.set(ACCESS_COOKIE, result.access_token, {
    httpOnly: true,
    sameSite: "lax",
    secure: process.env.NODE_ENV === "production",
    path: "/",
    maxAge: result.expires_in,
  });
  return response;
}
