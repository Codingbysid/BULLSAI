import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/server'

const PROTECTED_PREFIXES = ['/dashboard']

export async function middleware(request: NextRequest) {
	const { pathname } = request.nextUrl
	const isProtected = PROTECTED_PREFIXES.some((p) => pathname.startsWith(p))
	if (!isProtected) return NextResponse.next()

	// Rely on Supabase auth cookie presence
	const hasSession = request.cookies.has('sb-access-token') || request.cookies.has('sb:token')
	if (hasSession) return NextResponse.next()

	const url = request.nextUrl.clone()
	url.pathname = '/auth/login'
	url.searchParams.set('redirectedFrom', pathname)
	return NextResponse.redirect(url)
}

export const config = {
	matcher: ['/dashboard/:path*']
}
