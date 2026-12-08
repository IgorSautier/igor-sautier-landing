// IndexNow: after each production deploy, tells Bing (which feeds ChatGPT search) and the other
// IndexNow engines which pages are new or changed, so they crawl them within hours instead of weeks.
// "Changed" = new address in sitemap.xml, or a different <lastmod> than the sitemap that was live before.
// Never fails the build: if anything goes wrong, it logs and the deploy goes on.
const fs = require('fs');
const path = require('path');

let before = null; // address -> lastmod, from the sitemap that was live before this deploy

const parse = xml => new Map([...xml.matchAll(/<loc>([^<]+)<\/loc>(?:\s*<lastmod>([^<]+)<\/lastmod>)?/g)]
  .map(m => [m[1].trim(), (m[2] || '').trim()]));

module.exports = {
  async onPreBuild({ inputs }) {
    if (process.env.CONTEXT !== 'production') return;
    try {
      const res = await fetch(`https://${inputs.host}/sitemap.xml`, { signal: AbortSignal.timeout(15000) });
      if (res.ok) before = parse(await res.text());
      else console.log(`IndexNow: the live sitemap answered ${res.status}, nothing will be sent`);
    } catch (e) {
      console.log(`IndexNow: could not read the live sitemap (${e.message}), nothing will be sent`);
    }
  },

  // Runs once the new version is live, so the engines fetch the updated pages
  async onSuccess({ inputs, constants }) {
    if (process.env.CONTEXT !== 'production' || !before) return;
    try {
      const after = parse(fs.readFileSync(path.join(constants.PUBLISH_DIR, 'sitemap.xml'), 'utf8'));
      const urlList = [...after].filter(([loc, lastmod]) => before.get(loc) !== lastmod).map(([loc]) => loc);
      if (!urlList.length) return console.log('IndexNow: no new or changed page');
      const res = await fetch('https://api.indexnow.org/indexnow', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json; charset=utf-8' },
        body: JSON.stringify({ host: inputs.host, key: inputs.key, keyLocation: `https://${inputs.host}/${inputs.key}.txt`, urlList }),
        signal: AbortSignal.timeout(15000)
      });
      console.log(`IndexNow: ${urlList.length} page(s) sent, answer ${res.status}`);
      urlList.forEach(u => console.log(`  ${u}`));
    } catch (e) {
      console.log(`IndexNow: not sent (${e.message})`);
    }
  }
};
