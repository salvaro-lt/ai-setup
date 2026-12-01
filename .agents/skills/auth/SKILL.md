---
name: auth
description: >
  Sign-in for digimuza apps built from system-template: Better Auth in the app
  (apps/web server/auth) as an OpenID Connect client of the client's own
  identity provider, /api/identity/*, /auth/complete, admission (invites,
  SUPER_USER_EMAILS), app."authSessions", account sessions, logout. Use when
  the user mentions sign-in, login, Better Auth, OIDC, SSO, the identity
  provider, issuer, redirect URI, OIDC_* env, SESSION_SECRET,
  SUPER_USER_EMAILS, invites, "no access", error=oauth, or a sign-in error.
---

# Sign-in (Better Auth as an OIDC client)

Read README → "Sign-in" and `apps/web/server/auth/README.md` first.

There is one app and one domain. The client's identity provider (any OpenID
Connect issuer: Keycloak, Authentik, Entra ID, Google Workspace, Dex locally)
proves who someone is; Better Auth in the app runs the OIDC flow and keeps a
broker session; the app decides access in SQL. An IdP user without an invite or
a `SUPER_USER_EMAILS` address gets "no access". The shared issuer offers a passkey shortcut by default. Enable both shortcuts with OIDC_PASSWORDLESS=true after configuring issuer email delivery. The issuer handles credentials. Generic OIDC providers use the provider button.

## Where things live (`apps/web`)

| Concern | File |
| - | - |
| Better Auth config: genericOAuth provider `oidc`, discovery, PKCE, ID-token verification, cookie prefix `app`, `subject` on the session | `server/auth/better-auth.ts` |
| The one Better Auth route browsers reach: the IdP callback `/api/identity/callback/oidc` (every other `/api/identity/*` path is 404; sign-in, session and sign-out run server-side via `broker.api`) | `app/api/identity/[...all]/route.ts`, `brokerHttpHandler` |
| Broker state (schema `identity`: `user`, `session`, `account`, `verification`; IdP tokens encrypted) | `drizzle/0049_better_auth_identity.sql`, `server/db/identity-schema.ts` |
| Admission, per-request session check, revocation, sign-out | `server/auth/service.ts` |
| App boundary: `POST /api/auth/sign-in`, `GET /auth/complete`, `GET /api/auth/session`, `POST /api/auth/logout` | `server/auth/http.ts`, `app/api/auth/[action]/route.ts`, `app/auth/complete/route.ts` |
| Invite + return path across the IdP round trip (encrypted `business_sign_in` cookie, 30 min) | `server/auth/cookies.ts` |
| SQL admission (`app_commands.admit`) and the principal check | `drizzle/0049_better_auth_identity.sql`, redefined in `drizzle/0055_admission_email_trust.sql` (verified-email-only updates, absolute session end) |
| Session in server components, `requireSession()` | `server/auth/next.ts`, `lib/system-server.ts` |
| Server-action logout | `lib/auth/sign-out.ts`, `app/login/actions.ts` |
| Cookie refresh (sliding expiry; guards nothing) | `proxy.ts` |
| Pages | `app/login`, `app/sign-in` (provider button and optional passwordless shortcuts), `app/invite`, `app/sign-out`, `app/app/account` (profile, devices, access) |
| Local IdP | Dex in `compose.yaml`, users and client in `dev/dex.yaml` |

## Flow

`/login` or `/invite?token=…` → `/sign-in` → the selected option posts to
`/api/auth/sign-in`, which stores the invite token and return path in the
encrypted `business_sign_in` cookie and returns the IdP's authorize URL
(authorization code + PKCE) → the person signs in at the IdP → IdP redirects to
`/api/identity/callback/oidc` → Better Auth verifies the ID token, stores the
account and a broker session (the issuer's `sub` is copied onto it as
`subject`) → `/auth/complete` admits it with `app_commands.admit`: an existing
identity `oidc|<sub>`, a valid invite for the verified email, or a verified
`SUPER_USER_EMAILS` address → row in `app."authSessions"` (id = broker session
id) and `app.identities` (provider `oidc`) → `/app` (or the return path).
Every request re-checks the broker session and the `authSessions` row, subject
and active user in SQL, so revoking a session or suspending a user takes effect
at once. A refused broker session is deleted immediately.

Admission reads `email` / `email_verified` from the ID token Better Auth stored
on the OIDC account for this sign-in (`idTokenEmailClaims`), not from Better
Auth's user row, whose `emailVerified` is sticky (`stored || claim`). An
already-linked user's stored email changes only when the issuer says the new one
is verified; an unverified claim never renames the account or clears its
verified state. AI role tools (`roles.assign_roles`, `roles.revoke_role`, …)
resolve a user by email only when that email is verified.

Sessions have an absolute end: `app."authSessions"."expiresAt"` is 30 days from
admission and `app_authz.principal()` refuses the row afterwards, however active
the browser is (Better Auth's broker session slides, but cannot outlive it). The
person signs in again.

Logout (`POST /api/auth/logout` or the server action) revokes the
`authSessions` row, ends the broker session and, when the issuer advertises
`end_session_endpoint`, sends the browser there (RP-initiated logout) with
`post_logout_redirect_uri=<SITE_URL>/sign-in`; otherwise straight to `/sign-in`.
If the database or broker is down it still expires every `app.*` /
`__Secure-app.*` cookie the browser sent (and answers 503).

Carry-over from Supabase Auth (migration 0049, one time per user): an active
user whose only identity is the retired `supabase` one is linked to the issuer's
subject by verified email on their first OIDC sign-in. All Supabase sessions were
revoked by that migration.

**Trust in the IdP's `email_verified`.** Three paths match by email alone: the
Supabase carry-over above, invite acceptance, and the `SUPER_USER_EMAILS`
bootstrap of the first Super. Each trusts the issuer's `email_verified=true`
claim completely. The client's IdP must therefore never mark an address verified
that its user did not prove (no self-service email change without
re-verification, no admin-typed addresses flagged verified, no federated
upstreams whose verification it does not check). With an IdP that cannot
guarantee this, someone could claim a pending invite, a not-yet-migrated
Supabase account or the first Super seat. Check this when configuring a client's
IdP (step 4 below) and finish the Supabase carry-over and first-Super sign-in
promptly.

## Configure a client's identity provider

1. Create a **confidential** OIDC client (web app, authorization code flow, PKCE
   allowed) at the client's IdP.
2. Redirect URI: `<SITE_URL>/api/identity/callback/oidc`, exactly, per environment
   (dev, staging, production each have their own `SITE_URL`).
3. Post-logout redirect URI: `<SITE_URL>/sign-in` (only used when the issuer has an
   `end_session_endpoint`).
4. Claims: the ID token must carry `email` and `email_verified=true` (admission
   reads them from the ID token; a userinfo-only claim is not enough).
   New users are admitted only by verified email (invite or `SUPER_USER_EMAILS`);
   `sub` must be stable per person, since it is the identity key. The IdP must
   only ever set `email_verified=true` for addresses the user proved (see
   "Trust in the IdP's `email_verified`").
5. Scopes: `openid email profile` (the default of `OIDC_SCOPES`); change only if the
   IdP needs more to release `email`.
6. In Infisical (`/`, per environment): `OIDC_ISSUER` (the issuer URL; Better Auth
   reads `<issuer>/.well-known/openid-configuration`), `OIDC_CLIENT_ID`,
   `OIDC_CLIENT_SECRET`, optionally `OIDC_SCOPES` and `OIDC_PROVIDER_NAME` (the
   button label, default "SSO"). Then redeploy.

Some IdPs (e.g. Entra ID) don't send `email` or `email_verified` by default: map
them as claims first, or new users and the Supabase carry-over are refused.

## Rules

- Modules never handle sign-in. Procedures guard with
  `requirePermission(ctx.sys, ctx.actor, …)`; access comes from the platform's
  roles only, never from IdP claims, groups or Better Auth user fields.
- The browser never gets an IdP token: Better Auth keeps them encrypted in the
  `identity` schema; the browser only holds Better Auth's HttpOnly cookies.
- One provider, no account linking: Better Auth never merges identities by email;
  the app matches by verified email only at admission of a new user (and the
  one-time Supabase carry-over).
- Nothing environment-specific at build time: `SITE_URL`, `OIDC_*`,
  `SESSION_SECRET` are read at runtime (`server/config.ts`).
- `SESSION_SECRET` is the Better Auth secret: it signs the session cookies and
  encrypts the stored IdP tokens and the `business_sign_in` cookie.
- Tests: `test/auth/*.test.ts` (boundary, revocation, performance),
  `test/integration/auth.test.ts` (real Dex), `e2e/tests/auth.spec.ts`.

## Troubleshooting

| Symptom | Cause / fix |
| - | - |
| `/login?state=no-access` | Signed in at the IdP, but no system account: invite the address, or add it to `SUPER_USER_EMAILS` (first Super only) |
| Signed out about a month after signing in, while active | Expected: sessions end 30 days after admission (`authSessions.expiresAt`); sign in again |
| `/sign-in?error=oauth` | The OIDC round trip or admission failed. Check: redirect URI registered exactly as `<SITE_URL>/api/identity/callback/oidc`; `SITE_URL` is the public origin; client ID/secret; the IdP returns `email` with `email_verified=true` (a new user with an unverified email is refused); the issuer's clock and ID-token signature; the app logs for `/auth/complete` |
| Sign-in button errors before leaving the app | IdP discovery unreachable: `OIDC_ISSUER` wrong, or `<issuer>/.well-known/openid-configuration` not reachable from the server |
| IdP shows "invalid redirect_uri" | Redirect URI not registered for this environment's `SITE_URL` |
| Logout returns to the IdP and stays there | Post-logout URI `<SITE_URL>/sign-in` not registered at the IdP |
| Everyone signed out after a deploy | `SESSION_SECRET` changed |
| Existing user lands on "no access" after the move from Supabase | The IdP email differs from the stored one, is unverified, or the user already has another `oidc` identity; fix the email at the IdP or re-invite |
| Local sign-in | Dex at http://127.0.0.1:56340/dex, users in `apps/web/dev/dex.yaml`, password `password`; the dev Super is `migration-demo@example.test` |
