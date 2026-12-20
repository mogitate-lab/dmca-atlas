// Site-wide settings. Everything that must change before publishing lives here
// (or can be overridden with the environment variables noted next to it).
const env = (typeof process !== 'undefined' ? process.env : {}) || {};

export const SITE = {
  name: 'DMCA Atlas',
  tagline: 'Who requests code takedowns on GitHub, 2011\u20132026',
  // Public URL of the site. Not registered yet. Env: SITE_URL
  siteUrl: env.SITE_URL || 'https://dmca-atlas.pages.dev',
  // Public repository. Env: REPO_URL
  // `npm run build:release` fails while this still contains "REPLACE-ME".
  repoUrl: env.REPO_URL || 'https://github.com/mogitate-lab/dmca-atlas',
  // GoatCounter site code (the part before .goatcounter.com). Empty = no script is emitted. Env: GOATCOUNTER_CODE
  goatcounterCode: env.GOATCOUNTER_CODE || 'mogitate-lab',
  // Source repositories (facts, not settings)
  dmcaRepo: 'https://github.com/github/dmca',
  transparencyRepo: 'https://github.com/github/transparency',
  buildDate: env.BUILD_DATE || new Date().toISOString().slice(0, 10),
};
SITE.issuesUrl = SITE.repoUrl.replace(/\/$/, '') + '/issues';
SITE.repoIsPlaceholder = /REPLACE-ME/.test(SITE.repoUrl);
