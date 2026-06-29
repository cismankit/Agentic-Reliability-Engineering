/** @type {import('next').NextConfig} */

const isStandalone =
  process.env.NEXT_STANDALONE === "1" ||
  process.env.NEXT_OUTPUT === "standalone";

const useCustomDomain =
  process.env.NEXT_PUBLIC_USE_CUSTOM_DOMAIN === "true" ||
  process.env.GITHUB_PAGES_CUSTOM_DOMAIN === "true";

function githubPagesBasePath() {
  if (useCustomDomain) return "";
  const repo = process.env.GITHUB_REPOSITORY;
  if (repo) {
    const name = repo.split("/")[1];
    if (name) return `/${name}`;
  }
  const fromEnv = process.env.NEXT_PUBLIC_BASE_PATH;
  if (fromEnv !== undefined) return fromEnv;
  return "";
}

const basePath = githubPagesBasePath();

const nextConfig = {
  ...(isStandalone ? { output: "standalone" } : { output: "export" }),
  ...(basePath ? { basePath, assetPrefix: `${basePath}/` } : {}),
  trailingSlash: true,
  images: { unoptimized: true },
};

export default nextConfig;
