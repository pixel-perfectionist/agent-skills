// Signs a session's Browser pane into the local dev server without the
// dev-login key ever leaving this process (frontend/CLAUDE.md → "Reaching an
// authenticated page locally": the process reads the key, never the agent).
//
// Start it once from frontend/, in the background:
//   set -a; for f in .env.local .env.development.local; do [ -f "$f" ] && . "./$f"; done; set +a
//   exec node ../.claude/skills/orchestrate/scripts/dev-login-relay.mjs
// Then navigate any Browser pane to http://localhost:3990/?callbackUrl=/some/path
//
// It POSTs /api/auth/dev-login with the key header, then replays the
// response's host-only cookies on a 302 back to the app. Cookies are not
// scoped by port, so they reach the app on localhost:<dev port>. Loopback
// only: never expose it on a LAN or a tunnel.
import http from 'node:http';

const APP = process.env.RELAY_APP_ORIGIN ?? 'http://127.0.0.1:3000';
const PORT = Number(process.env.RELAY_PORT ?? 3990);
const KEY = process.env.DEV_LOGIN_KEY;
if (!KEY) {
  console.error('DEV_LOGIN_KEY not set in the sourced env files');
  process.exit(1);
}

// The Host a loopback browser sends. Any other is DNS rebinding: the cookies
// would land on the attacker's name and reach its server once it rebinds.
const HOSTS = new Set([`localhost:${PORT}`, `127.0.0.1:${PORT}`, `[::1]:${PORT}`]);

http
  .createServer(async (req, res) => {
    // Nor may a cross-site page sign this browser in (login CSRF).
    if (
      !HOSTS.has(req.headers.host ?? '') ||
      req.headers['sec-fetch-site'] === 'cross-site'
    ) {
      res.writeHead(403).end();
      return;
    }
    const url = new URL(req.url ?? '/', `http://localhost:${PORT}`);
    if (url.pathname !== '/') {
      res.writeHead(404).end();
      return;
    }
    const callbackUrl = url.searchParams.get('callbackUrl') ?? '/';
    try {
      const r = await fetch(`${APP}/api/auth/dev-login`, {
        method: 'POST',
        redirect: 'manual',
        headers: {
          'content-type': 'application/json',
          'x-decipher-dev-login-key': KEY,
          // The pane's own cookies, so dev-login reuses a live session rather
          // than signing in again (Django allows 5 logins a minute per email).
          ...(req.headers.cookie ? { cookie: req.headers.cookie } : {})
        },
        body: JSON.stringify({ callbackUrl })
      });
      const data = await r.json().catch(() => null);
      if (!r.ok || !data || typeof data.redirectTo !== 'string') {
        console.log(`dev-login answered ${r.status}`);
        res
          .writeHead(502, { 'content-type': 'text/plain; charset=utf-8' })
          .end(`dev-login failed (${r.status}): ${data?.error ?? 'no detail'}`);
        return;
      }
      const cookies = r.headers.getSetCookie();
      const target = new URL(data.redirectTo);
      const location = `http://localhost:${target.port || 3000}${target.pathname}${target.search}`;
      console.log(`signed in, ${cookies.length} cookies, to ${target.pathname}`);
      res
        .writeHead(302, { location, 'set-cookie': cookies, 'cache-control': 'no-store' })
        .end();
    } catch (error) {
      console.log(`relay error: ${error.message}`);
      res.writeHead(502).end('relay could not reach the dev server');
    }
  })
  .listen(PORT, '127.0.0.1', () => console.log(`relay on http://localhost:${PORT}`));
