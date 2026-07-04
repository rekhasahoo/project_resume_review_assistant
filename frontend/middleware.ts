// NOTE: Auth is enforced client-side (see components/layout/Header.tsx and hooks/useAuth.ts)
// since the JWT is stored in localStorage, which middleware (server-side) cannot read.
// This file is a placeholder; if you later store the token in a cookie, you can
// add real server-side redirect logic here using NextRequest.cookies.
import { NextResponse } from "next/server";

export function middleware() {
  return NextResponse.next();
}

export const config = {
  matcher: [],
};
