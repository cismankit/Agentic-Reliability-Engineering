# Custom domain on GitHub Pages

When DNS for `agenticreliability.ai` points at GitHub Pages:

1. Copy `CNAME.example` to `CNAME` (single line: `agenticreliability.ai`).
2. Set repository variable `GITHUB_PAGES_CUSTOM_DOMAIN=true`.
3. Enable the domain under repo **Settings → Pages**.

Until then, do not add `CNAME` — project sites use `https://<user>.github.io/<repo>/`.
