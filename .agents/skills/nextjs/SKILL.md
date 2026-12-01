---
name: nextjs
description: >-
  Next.js 16 (App Router) rules for digimuza apps built from system-template:
  server vs client components, runtime env (one image, many environments),
  proxy.ts, the session, data with useAppData / useAppCommand, shadcn/ui, i18n.
  Covers apps/web. Use when editing pages, layouts, route handlers, server
  actions, proxy, or app configuration.
---

# Next.js (main framework)

Next.js 16 App Router, React 19, Turbopack, `output: "standalone"`. This version
has breaking changes: read the relevant guide in `node_modules/next/dist/docs/`
before writing code you're unsure about.

## Hard rules

- **One image, many environments.** Never read config from `NEXT_PUBLIC_*`:
  Next inlines those at build time. Config is read at runtime on the server
  (`applicationConfig()` in `server/config.ts`, env + Infisical; in the
  container `scripts/start.mjs` loads Infisical first) and passed to client
  components as props when they need it.
- Every page is dynamic (`export const dynamic = "force-dynamic"` in the root
  layout); nothing environment-specific is prerendered.
- **Access:** pages under `/app` call `requireSession({ permission })`
  (redirects); every procedure re-checks on the server. UI checks (`<Can>`,
  `useCan`) are hints only.
- The browser never talks to Postgres, S3 or the identity provider's APIs. Data
  goes through `POST /api/rpc/<procedure>` only; the session is Better Auth's
  HttpOnly cookie, IdP tokens stay encrypted on the server.
- Middleware is `proxy.ts` (Node runtime). It only refreshes Better Auth's
  session cookies (sliding expiry); it guards nothing. Keep `/api/health`,
  `/api/identity/`, `/api/v1`, `/api/ingest`, `/mcp/` and `/.well-known/` out of
  its matcher. Sign-in itself: the `auth` skill.
- `api/files/upload/` stays out of the matcher too: Next buffers the body of every proxied request and cuts it at 10 MB, which truncated uploads.
- Files are served by `/files/*` from the private S3 bucket after a permission
  check; never link a public or presigned bucket URL.
- Server-only modules start with `import "server-only"`.

## Patterns

| Need | Pattern |
| --- | --- |
| Data in a page | server page does `requireSession()` and optionally `prefetchAppQuery("module.list", args)` inside `<PrefetchedQueries>` (`lib/query/server.tsx`); the client view calls `useAppData("module.list", args)` (React Query, `lib/query/provider.tsx`). No live subscriptions: `refetchInterval` or invalidation after writes |
| Mutations from UI | `useAppCommand("module.create")` + `useAction()` from `components/app/use-action` (toasts with error code and operation ID). Cache invalidation per procedure family: `lib/query/cache.ts` |
| Typed procedures | names, inputs and outputs come from `lib/api/contracts.ts`; add a module's contracts there |
| Server-side calls | `(await application()).procedures.invoke(name, identity, input)` from `server/application.ts`; session in server components: `loadSession()` / `requireSession()` in `lib/system-server.ts` |
| Server actions | `"use server"` files; never return secrets |
| Agent API | route handlers under `app/api/v1/*` take `Authorization: Bearer <api key>` and call the same services; decide nothing there |
| UI | shadcn/ui in `components/ui` (`npx shadcn@latest add <name>`), app pieces in `components/app`, Lucide icons, Tailwind v4 tokens; the client's accent is `--primary` |
| Layout | Use the space: pages are full width with a small gutter (`components/app/content-frame.tsx`), tables and lists stretch edge to edge, no centred `max-w-*` wrappers around data. Only settings forms (`COLUMN`) and chat text keep a reading measure |
| UI design | Every UI change, however small, goes through the `impeccable` skill: context step, craft floor while editing, `polish` + detector at the end, and a look at desktop and phone widths in light and dark |
| Strings | `getT()` (server) / `useT()` (client), keys in `lib/i18n/messages.ts`, `lt` and `en` |
| Brand | `packages/brand` (`@app/brand`) only; `apps/web/brand.ts` re-exports it |

## Checks before you finish

`pnpm typecheck && pnpm lint && pnpm test && pnpm build`. For UI changes, look
at the page in light and dark, desktop and phone.
