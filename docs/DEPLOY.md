# Production deployment

Deploy **marketing site** (`web/`) and **remote MCP + REST API** (`python -m are.mcp_remote`) for `agenticreliability.ai`.

## Domain map

| Host | Host platform | Repo path |
|------|-------------|-----------|
| `agenticreliability.ai` (apex) | Vercel | `web/` |
| `api.agenticreliability.ai` | Railway or Fly.io | Root `Dockerfile` |
| `docs.agenticreliability.ai` | Vercel or GitHub Pages | Optional (site also has `/docs`) |

**MCP clients (SSE):** `https://api.agenticreliability.ai/mcp/sse`  
**MCP messages:** `https://api.agenticreliability.ai/mcp/messages/`

DNS: apex → Vercel; `api` CNAME → Railway/Fly hostname.

## Production environment variables

| Variable | Set on | Value (example) |
|----------|--------|-----------------|
| `ARE_API_KEY` | API | Long random secret; gates `/api/v1/*` via `X-ARE-API-Key` or `Bearer` |
| `ARE_CORS_ORIGINS` | API | `https://agenticreliability.ai,https://www.agenticreliability.ai` |
| `NEXT_PUBLIC_ARE_API_URL` | Vercel (`web/`) | `https://api.agenticreliability.ai` (no trailing slash; build-time) |

If `ARE_API_KEY` is set, also add `NEXT_PUBLIC_ARE_API_KEY` on Vercel (same value) for live status and server fetches.

API hosts set `PORT` automatically (Railway/Fly); entrypoint: `are/mcp_remote/__main__.py` → uvicorn on `PORT` or `ARE_PORT` (default `8080`).

## Step-by-step: API (Railway)

1. New Railway project → deploy this repo from GitHub.
2. Use root **`Dockerfile`** (same as `docker-compose.yml` service `are-api`). Start: `python -m are.mcp_remote`.
3. Variables: `ARE_API_KEY`, `ARE_CORS_ORIGINS` (see table above).
4. Custom domain: `api.agenticreliability.ai`.
5. Verify:

```bash
curl -s https://api.agenticreliability.ai/health
curl -s -H "X-ARE-API-Key: $ARE_API_KEY" https://api.agenticreliability.ai/api/v1/status
```

**Fly.io (alternative):** from repo root — `fly launch`, `fly secrets set ARE_API_KEY=... ARE_CORS_ORIGINS=...`, `fly deploy`, `fly certs add api.agenticreliability.ai`. Same Docker image and CMD as compose.

**Local reference:**

```bash
docker compose up --build
# http://localhost:8080/health  ·  http://localhost:3000
```

## Step-by-step: Web (Vercel)

```bash
cd web
vercel link
vercel env add NEXT_PUBLIC_ARE_API_URL production   # https://api.agenticreliability.ai
vercel env add NEXT_PUBLIC_ARE_API_KEY production   # if ARE_API_KEY is set on API
vercel --prod
```

Add `agenticreliability.ai` in Vercel → Domains. Dev workflow: `npm install && npm run dev` with `NEXT_PUBLIC_ARE_API_URL=http://localhost:8080` ([`web/README.md`](../web/README.md)).

## Cursor — remote MCP

Settings → MCP (or `.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "are-remote": {
      "url": "https://api.agenticreliability.ai/mcp/sse",
      "headers": {
        "X-ARE-API-Key": "your-production-ARE_API_KEY"
      }
    }
  }
}
```

Local stdio: [`mcp-config.example.json`](../mcp-config.example.json) (`python -m are.mcp_server`).

## Pre-flight checks

From repo root:

```bash
python -m pytest tests/test_mcp_remote.py -q
test -d web && echo "web/ OK"
```

After deploy: `/health` public; `/api/v1/status` returns 401 without key when `ARE_API_KEY` is set.

## Files

- [`docker-compose.yml`](../docker-compose.yml) — `are-api` + `web` env wiring
- [`Dockerfile`](../Dockerfile) — API image
- [`web/Dockerfile`](../web/Dockerfile) — optional web container (`NEXT_PUBLIC_ARE_API_URL` build arg)

## GitHub Pages (static marketing + app UI)

GitHub Pages serves **static files only**. It cannot run the Python ARE API, MCP remote server, or Next.js `standalone` Node server. Host the API separately (Railway, Fly.io, etc. — see above) and point the site at it with `NEXT_PUBLIC_ARE_API_URL`.

| What works on Pages | What does not |
|---------------------|---------------|
| Marketing routes (`/`, `/platform`, `/docs`, …) | `python -m are.mcp_remote` on Pages |
| `/app/*` dashboard UI (browser calls remote API) | Server-side API routes or MCP SSE on the Pages host |
| Live widgets when API URL + CORS are configured | Build-time fetches to `localhost` |

### One-time repo setup

1. **Settings → Pages → Build and deployment → Source:** GitHub Actions (workflow [`.github/workflows/deploy-pages.yml`](../.github/workflows/deploy-pages.yml)).
2. **Settings → Secrets and variables → Actions:**
   - Variable `NEXT_PUBLIC_ARE_API_URL` — e.g. `https://api.agenticreliability.ai` (required for live `/app` and homepage status; not `http://localhost:8080`).
   - Secret `NEXT_PUBLIC_ARE_API_KEY` — optional; same value as `ARE_API_KEY` on the API when auth is enabled.
   - Variable `GITHUB_PAGES_CUSTOM_DOMAIN` — set to `true` when using a custom apex domain on Pages (clears `basePath` / `assetPrefix` in [`web/next.config.mjs`](../web/next.config.mjs)).
3. After the first successful workflow run, open the deployment URL from the Actions tab or **Settings → Pages**.

### URL patterns

- **Project site** (default): `https://<user>.github.io/<repo>/` — CI sets `basePath` from `GITHUB_REPOSITORY` automatically.
- **Custom domain** (optional): copy [`web/public/CNAME.example`](../web/public/CNAME.example) to `web/public/CNAME` with `agenticreliability.ai`, configure DNS, set `GITHUB_PAGES_CUSTOM_DOMAIN=true`, and add the domain under **Pages → Custom domain**.

### Local static export check

```bash
cd web
export GITHUB_REPOSITORY=your-user/your-repo   # project site base path
npm ci && npm run build
# output: web/out/
```

Docker / `docker compose` still use `NEXT_STANDALONE=1` in [`web/Dockerfile`](../web/Dockerfile) for `output: "standalone"` — unchanged from Pages export.

