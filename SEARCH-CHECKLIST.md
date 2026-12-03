# Getting the Asset Manager found in Google and other search engines

Done in the build (build.py, pages.py): page title and description, canonical link, Open Graph and Twitter card with og.png,
JSON-LD (SoftwareApplication and FAQPage, matching the visible FAQ), visible static "About" text, robots.txt, sitemap.xml,
separate indexable pages (privacy, terms, contact, register), a 404 page, no external scripts or fonts.

Still to do, in order (needs your accounts, so I cannot do them):
1. Publish: create the GitHub repo (suggested kayglor/nexvorahub-asset-manager), push this folder, turn on GitHub Pages
   (branch main, root), set custom domain assets.nexvorahubconnection.com, add a DNS CNAME record `assets` -> kayglor.github.io,
   then tick Enforce HTTPS. (CNAME file is already here.)
2. Google Search Console (search.google.com/search-console): Add property. A Domain property (DNS TXT record on
   nexvorahubconnection.com) covers Studio and this app together. Verify, then Sitemaps -> submit https://assets.nexvorahubconnection.com/sitemap.xml.
   Then URL Inspection -> paste the home URL -> Request indexing. Indexing usually takes days to a few weeks.
3. Bing Webmaster Tools (bing.com/webmasters): Import from Google Search Console. Covers Bing, Yahoo and DuckDuckGo.
4. Check: Rich Results Test (search.google.com/test/rich-results) on the home URL; PageSpeed Insights; share the link on LinkedIn
   to confirm the preview image shows.
5. Links and authority: link to the app from studio.nexvorahubconnection.com, your LinkedIn company page and posts; search engines
   rank pages other sites link to.
6. Later: one static page per search intent (asset register valuation, keep or repair or replace calculator, ISO 55001 self-assessment)
   with real worked examples; each gets its own entry in sitemap.xml.
7. Before going public: replace the interim LinkedIn link (build with AM_LINKEDIN=https://www.linkedin.com/in/kayode-akintayo-cfm/ python3 build.py (already used)),
   and have the legal and privacy pages reviewed by a lawyer for your company name and jurisdiction.
