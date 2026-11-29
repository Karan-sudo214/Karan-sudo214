import { mkdirSync, writeFileSync } from "node:fs";

const USERNAME = "Karan-sudo214";
const API_ROOT = "https://api.github.com";
const API_HEADERS = {
  Accept: "application/vnd.github+json",
  "X-GitHub-Api-Version": "2022-11-28",
  "User-Agent": "Karan-GitHub-Profile-Analytics",
  ...(process.env.GH_TOKEN ? { Authorization: `Bearer ${process.env.GH_TOKEN}` } : {}),
};

async function fetchJson(url) {
  const response = await fetch(url, { headers: API_HEADERS });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`GitHub API request failed (${response.status}) for ${url}: ${detail.slice(0, 240)}`);
  }
  return response.json();
}

function escapeXml(value) {
  return String(value).replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&apos;",
  })[char]);
}

function compactNumber(value) {
  return new Intl.NumberFormat("en", { notation: "compact", maximumFractionDigits: 1 }).format(value);
}

function buildSvg({ repos, stars, forks, languages, updatedAt }) {
  const width = 1200;
  const height = 510;
  const colors = ["#22d3ee", "#818cf8", "#c084fc", "#34d399"];
  const totalBytes = Object.values(languages).reduce((sum, value) => sum + value, 0);
  const topLanguages = Object.entries(languages)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 4);

  const cards = [
    { label: "PUBLIC REPOSITORIES", value: compactNumber(repos.length), accent: "#22d3ee" },
    { label: "PUBLIC STARS", value: compactNumber(stars), accent: "#818cf8" },
    { label: "PUBLIC FORKS", value: compactNumber(forks), accent: "#c084fc" },
  ].map((card, index) => {
    const x = 46 + index * 374;
    return `
      <g transform="translate(${x} 120)">
        <rect width="340" height="118" rx="18" fill="#0c1428" stroke="#263653"/>
        <rect width="4" height="78" x="0" y="20" rx="2" fill="${card.accent}"/>
        <text x="24" y="38" fill="#91a4c3" font-family="Arial,Helvetica,sans-serif" font-size="13" font-weight="700" letter-spacing="1.8">${card.label}</text>
        <text x="24" y="88" fill="#f1f5f9" font-family="Arial,Helvetica,sans-serif" font-size="43" font-weight="700">${card.value}</text>
      </g>`;
  }).join("");

  let languageRows = "";
  if (topLanguages.length === 0 || totalBytes === 0) {
    languageRows = '<text x="70" y="345" fill="#91a4c3" font-family="Arial,Helvetica,sans-serif" font-size="18">Language data will appear as public code repositories are added.</text>';
  } else {
    languageRows = topLanguages.map(([language, bytes], index) => {
      const y = 315 + index * 42;
      const percent = Math.max(1, Math.round((bytes / totalBytes) * 100));
      const barWidth = Math.round((percent / 100) * 640);
      const color = colors[index % colors.length];
      return `
        <text x="70" y="${y}" fill="#dbeafe" font-family="Arial,Helvetica,sans-serif" font-size="17" font-weight="600">${escapeXml(language)}</text>
        <rect x="270" y="${y - 17}" width="640" height="12" rx="6" fill="#17243b"/>
        <rect x="270" y="${y - 17}" width="${barWidth}" height="12" rx="6" fill="${color}"/>
        <text x="940" y="${y}" fill="#cbd5e1" font-family="Arial,Helvetica,sans-serif" font-size="16">${percent}%</text>`;
    }).join("");
  }

  const updatedLabel = new Intl.DateTimeFormat("en-IN", {
    day: "2-digit", month: "short", year: "numeric", timeZone: "Asia/Kolkata",
  }).format(updatedAt);

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img" aria-labelledby="title desc">
<title id="title">Karan Madan — GitHub public analytics</title>
<desc id="desc">Public repository, star, fork and programming language analytics, refreshed automatically from the GitHub REST API.</desc>
<defs>
  <linearGradient id="panel" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#070d1b"/><stop offset="1" stop-color="#10132b"/>
  </linearGradient>
  <linearGradient id="edge" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#22d3ee"/><stop offset=".55" stop-color="#818cf8"/><stop offset="1" stop-color="#c084fc"/>
  </linearGradient>
  <pattern id="grid" width="38" height="38" patternUnits="userSpaceOnUse">
    <path d="M38 0H0V38" fill="none" stroke="#93c5fd" stroke-opacity=".045"/>
  </pattern>
</defs>
<rect width="1200" height="510" rx="24" fill="url(#panel)"/>
<rect width="1200" height="510" rx="24" fill="url(#grid)"/>
<rect x="1" y="1" width="1198" height="508" rx="23" fill="none" stroke="url(#edge)" stroke-opacity=".55"/>
<text x="48" y="58" fill="#67e8f9" font-family="Arial,Helvetica,sans-serif" font-size="15" font-weight="700" letter-spacing="3">GITHUB / PUBLIC PROFILE SNAPSHOT</text>
<text x="48" y="91" fill="#f8fafc" font-family="Arial,Helvetica,sans-serif" font-size="25" font-weight="700">Karan Madan</text>
<text x="1150" y="58" text-anchor="end" fill="#94a3b8" font-family="Arial,Helvetica,sans-serif" font-size="14">REFRESHED ${updatedLabel}</text>
${cards}
<text x="48" y="282" fill="#67e8f9" font-family="Arial,Helvetica,sans-serif" font-size="14" font-weight="700" letter-spacing="2">LANGUAGE DISTRIBUTION</text>
${languageRows}
<text x="48" y="474" fill="#64748b" font-family="Arial,Helvetica,sans-serif" font-size="13">Source: GitHub REST API · Public repositories only · Private repository data is never displayed</text>
</svg>`;
}

async function main() {
  const reposUrl = `${API_ROOT}/users/${USERNAME}/repos?type=owner&per_page=100&sort=updated`;
  const allRepos = await fetchJson(reposUrl);
  const repos = allRepos.filter((repo) => !repo.private && !repo.fork);
  const stars = repos.reduce((sum, repo) => sum + (repo.stargazers_count ?? 0), 0);
  const forks = repos.reduce((sum, repo) => sum + (repo.forks_count ?? 0), 0);

  const languageResults = await Promise.all(repos.map(async (repo) => {
    if (!repo.languages_url) return {};
    try {
      return await fetchJson(repo.languages_url);
    } catch (error) {
      console.warn(`Skipping language data for ${repo.full_name}: ${error.message}`);
      return {};
    }
  }));

  const languages = {};
  for (const result of languageResults) {
    for (const [name, bytes] of Object.entries(result)) {
      languages[name] = (languages[name] ?? 0) + bytes;
    }
  }

  const svg = buildSvg({ repos, stars, forks, languages, updatedAt: new Date() });
  mkdirSync("assets", { recursive: true });
  writeFileSync("assets/github-analytics.svg", svg, "utf8");
  console.log(`Updated analytics for ${repos.length} public repositories.`);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
