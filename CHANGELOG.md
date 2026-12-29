# Changelog

## [Unreleased]

### Added
- Theatrum Tech, the new version of EuroTech Atlas: an atlas of European technology companies, in English, at theatrum.thinkopen.ro.
- 129 entries from 29 countries in 19 categories, imported from the old atlas, checked and corrected, plus many new ones.
- A page for every company, category and country; the European alternatives page; the tile map of Europe; search and filters.
- Suggestions from visitors: the suggest page (a form on the site, a GitHub issue, a pull request or an email) and a correction link on every company.
- Data downloads (JSON, CSV), an Atom feed, sitemap, structured data, light and dark themes, print styles.
- A privacy page, linked from the footer, the suggestion form and the About page.
- Lexio Rent (France), Coda One (United Kingdom) and Celtucom (Netherlands), suggested by visitors; 134 entries.

### Changed
- The About page states the rules in full: hardware sold under the company's own brand, software made in Europe, online services run by a European company, wherever the servers are, and no shops that resell other brands.

### Fixed
- Email notices through authenticated SMTP (sugestii/smtp.php on the server, template in smtp.exemplu.php), for hosts where mail() does not work.
- The suggestion form no longer fails with an error 500 when the server cannot send email: the suggestion is saved and the reason goes to sugestii/erori.log.

### Security
- Strict Content Security Policy, HSTS, no cookies, nothing loaded from other servers; the suggestion form has a signed token, a honeypot and a rate limit, and stores no IP addresses.
