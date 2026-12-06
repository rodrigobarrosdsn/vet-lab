import { NextRequest, NextResponse } from "next/server";
import { ACCESS_COOKIE, postUpstream, sessionResponse } from "../upstream";

export async function POST(request: NextRequest) {
  const body: unknown = await request.json();
  return sessionResponse(await postUpstream("/v1/auth/login", body));
}

export async function DELETE() {
  const response = new NextResponse(null, { status: 204 });
  response.cookies.delete(ACCESS_COOKIE);
  return response;
}
