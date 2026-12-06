import { NextRequest } from "next/server";
import { ACCESS_COOKIE, API_URL } from "../../upstream";

type Context = { params: Promise<{ path: string[] }> };

// Authenticated calls: /bff/v1/<path> → FastAPI /v1/<path> with the cookie as Bearer.
async function proxy(request: NextRequest, { params }: Context) {
  const { path } = await params;
  const token = request.cookies.get(ACCESS_COOKIE)?.value;
  const headers = new Headers();
  if (token) headers.set("Authorization", `Bearer ${token}`);
  const contentType = request.headers.get("content-type");
  if (contentType) headers.set("Content-Type", contentType);
  const hasBody = !["GET", "HEAD"].includes(request.method);

  const upstream = await fetch(
    `${API_URL}/v1/${path.join("/")}${request.nextUrl.search}`,
    {
      method: request.method,
      headers,
      body: hasBody ? await request.text() : undefined,
      cache: "no-store",
    },
  );
  return new Response(upstream.status === 204 ? null : upstream.body, {
    status: upstream.status,
    headers: {
      "Content-Type": upstream.headers.get("content-type") ?? "application/json",
    },
  });
}

export const GET = proxy;
export const POST = proxy;
export const PATCH = proxy;
export const DELETE = proxy;
