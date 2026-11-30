# jparedesDS portfolio

Personal portfolio of Jose Paredes, live at <https://jparedesds.com/>.

A static [Hugo](https://gohugo.io/) site with the
[Nightfall](https://github.com/LordMathis/hugo-theme-nightfall) theme vendored in
`themes/nightfall`. Nightfall is dark-only; there is no light mode. The site
includes the blog at `/en/blog/`, with search, tags, an archive and a FAQ.

## Requirements

- Hugo Extended 0.169.0 or newer (`hugo version` must say `extended`).
- [Dart Sass](https://sass-lang.com/dart-sass/) available as `sass` on `PATH`;
  Nightfall compiles its SCSS at build time.
- Node.js only to install Dart Sass (`npm install -g sass`); the site itself has
  no JavaScript build step.

## Commands

| Command | What it does |
| --- | --- |
| `hugo server` | Serve the site at <http://localhost:1313/> with live reload. |
| `hugo --gc --minify` | Build the production site into `dist/`. |
| `sass --version` | Check that Dart Sass is available. |

## Styles, scale and zoom

The theme's SCSS is compiled as-is; everything specific to this site lives in
`assets/css/site.css`, served as one minified, fingerprinted file. The root
font size is fluid (16px on phones, 18px from ~1540px wide) and every width is
in `rem`, so the layout reads at a comfortable size on 1080p/1440p screens at
100% browser zoom and still scales with browser zoom. Do not reintroduce a CSS
`zoom` on `body`. Gallery pages (projects, contact) opt into the wide
container with `wide = true` in their front matter.

## Verification

`python scripts/check_site.py` after `hugo --gc --minify` checks the built
site (needs `pip install pymupdf` for the CV PDF checks).

## Structure

```text
content/
  es/                  Spanish site, served at the root (default language)
    _index.md, about.md, projects.md, repositories.md, cv.md,
    contact.md, privacy.md
  en/                  English site under /en/, plus the blog
    blog/              Bilingual posts ({{< lang-panel es|en >}} sections)
    archive.md, faq.md, search.md, tags/   Blog pages under /en/blog/
assets/css/site.css    Site styles (one fingerprinted file)
data/repositories.json GitHub and Hugging Face data, refreshed on deploy
i18n/                  UI strings (es.toml, en.toml)
layouts/               Local overrides for Nightfall
  _shortcodes/gh-stat.html   Live repo/follower/model totals from data/
scripts/
  check_site.py        Verification of the built site
  update_repositories.py  Refreshes data/repositories.json
  cv/                  CV templates and print.ps1 (static/resume*.pdf)
themes/nightfall/      Vendored theme (MIT)
static/                Assets, standalone pages and legacy redirects
  cs2pov/              Legal pages for the YouTube/TikTok integrations
  propovcs2/           Redirect to propovcs2.com
  murdoku/             Murdoku app
  images/              Images used by the pages
  resume.pdf, resume-es.pdf, profile.jpg
  work/, projects/*/, blog/*/, es/blog/   Redirect pages for retired URLs
hugo.toml              Site config; params.hiddenRepos and
                       params.hiddenModelTags filter the Repositories page
```

Bilingual posts render Spanish first; `?lang=en` shows English, and links
from the English site carry it.

## Legacy routes

Retired URLs still resolve through small `noindex` HTML pages with a
`meta refresh`, a canonical URL and a visible link:

- `/work/`, `/work/trtw-tv/` and `/projects/ai-vision/`, `/projects/data-automation/`,
  `/projects/esports/`, `/projects/products/` → `/projects/`
- `/work/subany-video/` → <https://subany.site/>
- `/work/docflow-saas/` → <https://github.com/jparedesDS/docflow>
- `/work/pro-pov-cs2/` → `/propovcs2/`
- `/work/cleanyourphone/` → <https://cleanyourphone.org/>
- `/cleanyourmail/` → <https://cleanyourmail.org/>
- `/blog/`, `/es/blog/`, `/blog/posts/` and `/blog/categories/` → `/en/blog/`
- `/blog/2026/11/09/como-funciona-subany-video/` → the subany post (`?lang=es`)
- `/blog/about/` → `/about/`

The active legacy pages `/cs2pov/`, `/propovcs2/` and `/murdoku/` are copied to
`static/` and served unchanged. Do not remove them: `/cs2pov/` holds privacy and
terms pages required by the YouTube and TikTok APIs.

## Deployment

Pushing to `main` runs the `Deploy portfolio` workflow
(`.github/workflows/deploy.yml`): it installs Dart Sass, sets up Hugo Extended
0.169.0, builds into `dist/`, adds `dist/.nojekyll` and publishes `dist/` to the
`gh-pages` branch with `clean: true`. GitHub Pages serves that branch, so every
deploy fully replaces the previous output.

## ❤️ Support

If this project is useful to you, you can support my work on Ko-fi or Buy Me a Coffee ☕

<a href="https://ko-fi.com/jparedesds" target="_blank"><img src="https://storage.ko-fi.com/cdn/kofi2.png?v=6" alt="Support me on Ko-fi" width="222"/></a> <a href="https://buymeacoffee.com/jparedesds" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" width="200"/></a>

---

<div align="center">
  <sub>Built and maintained by <a href="https://github.com/jparedesDS">jparedesDS</a> · <a href="https://huggingface.co/jparedesDS">Hugging Face</a> · <a href="https://jparedesds.com/">jparedesds.com</a></sub>
</div>
