# ARE Marketing Site

Next.js marketing site for [Agentic Reliability Engineering](../README.md).

## Development

```bash
# From repo root — start the API first for live status
uvicorn are.mcp_remote.app:app --port 8080

# In this directory
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

## Environment

Create `web/.env.local` (optional):

```bash
NEXT_PUBLIC_ARE_API_URL=http://localhost:8080
NEXT_PUBLIC_ARE_API_KEY=your-key-if-set
```

`NEXT_PUBLIC_ARE_API_KEY` is only needed when `ARE_API_KEY` is set on the API.

## Build

```bash
npm run build
npm start
```

## Pages

| Route | Content |
|-------|---------|
| `/` | Hero, crisis thesis, live status |
| `/philosophy` | Loop → Program ladder, autonomy |
| `/platform` | CLI, MCP, workflows (fetched from API) |
| `/mcp` | stdio + remote SSE setup, tool list |
| `/docs` | Quickstart commands from README |
| `/pricing` | Open source + managed remote MCP |

## Deploy (Vercel)

```bash
cd web
vercel
```

Set `NEXT_PUBLIC_ARE_API_URL` to your hosted API (Railway, Fly, etc.).
