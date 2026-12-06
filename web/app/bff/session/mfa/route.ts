import { NextRequest } from "next/server";
import { postUpstream, sessionResponse } from "../../upstream";

export async function POST(request: NextRequest) {
  const body: unknown = await request.json();
  return sessionResponse(await postUpstream("/v1/auth/mfa", body));
}
