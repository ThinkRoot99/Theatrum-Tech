# Theatrum Tech

The atlas of European technology: companies and projects from Europe, with their country, city, category, licence,
whether they can be self-hosted and which services they can replace.

Site: <https://theatrum.thinkopen.ro/> · A [ThinkOpen](https://thinkopen.ro/) project, formerly EuroTech Atlas.

## How it is made

- `data/companies.json` is the only source of the data: the categories and one object per company.
- `python3 tools/build.py` makes the whole site from it: the home page with the map and the filters, a page for every
  company, category and country, the alternatives page, `companies.json` and `companies.csv` for download,
  `feed.xml`, `sitemap.xml`, `robots.txt` and `.htaccess`.
- `assets/`: the style, two small scripts (light/dark and the filters), the Noto fonts (SIL OFL) and the images.

Plain HTML and CSS, no dependencies, no build tools besides Python 3.12+, no cookies and nothing loaded from other servers.

## Adding or correcting an entry

Visitors can suggest a company or a correction on <https://theatrum.thinkopen.ro/suggest.html>: through the form
(`submit.php` saves it on the server in `sugestii/sugestii.jsonl` and sends a notice by email, through SMTP when `sugestii/smtp.php` exists, see `smtp.exemplu.php`), a GitHub issue
(the templates in `.github/ISSUE_TEMPLATE/`), a pull request or an email.

To add an entry yourself, edit `data/companies.json` and run `python3 tools/build.py`.

The fields:

| Field | Example |
| --- | --- |
| `slug` | `codeberg` (the page address) |
| `name`, `url` | `Codeberg`, `https://codeberg.org` |
| `country`, `city` | `DE`, `Berlin` (ISO country code) |
| `founded` | `2019` or `null` |
| `category` | one of the keys in `categories` |
| `description` | one or two short sentences |
| `products` | `["Codeberg", "Codeberg Pages"]` |
| `open_source` | `yes`, `partly` (apps open, service not) or `no` |
| `license`, `self_hostable` | `AGPL-3.0`, `true` |
| `replaces` | `["GitHub", "GitLab.com"]` |
| `owner` | `null`, or `{"name": "VTech", "country": "HK"}` when owned from outside Europe |
| `added`, `checked` | `YYYY-MM-DD` |

What gets in: a company or project founded in Europe or with its main legal entity in Europe; hardware sold under its own brand (wherever it is manufactured), software made in Europe, online services run by a European company (wherever the servers are); no shops that resell other brands (see the About page).

## Licence

Code: [MIT](LICENSE). Data and texts: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
Fonts: Noto, under the SIL Open Font License (`assets/fonts/OFL-noto.txt`).
