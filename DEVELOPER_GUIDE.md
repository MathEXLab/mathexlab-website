# Developer Guide

This guide explains how to set up the MathEXLab website locally for development and how to contribute changes.

## Prerequisites

You will need:
- [Git](https://git-scm.com/)
- [Hugo](https://gohugo.io/installation/) (extended version recommended)

### Installing Hugo

**macOS (Homebrew):**
```bash
brew install hugo
```

**Linux:**
```bash
sudo apt install hugo
```

**Windows:**
```bash
winget install Hugo.Hugo.Extended
```

Verify the installation:
```bash
hugo version
```

---

## Getting started

### 1. Clone the repository

```bash
git clone https://github.com/MathEXLab/mathexlab-website.git
cd mathexlab-website
```

### 2. Run the local development server

```bash
hugo server
```

Hugo will build the site and serve it at [http://localhost:1313](http://localhost:1313). The server watches for file changes and hot-reloads automatically — you do not need to restart it when editing content.

To include draft content (pages with `draft: true` in their front matter):
```bash
hugo server -D
```

---

## Project structure

```
mathexlab-website/
├── content/          # Site content (Markdown files)
│   ├── contact/
│   ├── gallery/
│   ├── people/
│   ├── positions/        # shown on the Contact page; only the single positions have pages
│   ├── publications/
│   ├── seminars/
│   └── software/
├── data/             # Research areas and the area of each paper (publication_topics.yaml)
├── static/           # Static assets (images, CSS, etc.)
├── layouts/          # Custom HTML templates
├── themes/ananke/    # Former base theme, no longer used
├── scripts/          # Utility scripts (e.g. Google Scholar scraper)
├── public/           # Built output — do not commit
└── hugo.toml         # Site configuration
```

### Key things to know

- **Content lives in `content/`** — each section corresponds to a subfolder. Most pages are Markdown files with YAML front matter.
- **Images and other assets go in `static/`** — they are served at the root URL (e.g. `static/images/foo.png` → `/images/foo.png`).
- **The site uses no theme** — every template is in `layouts/`, the stylesheet is `static/css/custom.css` and the script is `static/js/site.js`. `themes/ananke/` is no longer used.
- **Do not commit the `public/` directory** — it is the built output and is excluded by `.gitignore`.

---

## Contributing changes

> **All changes must go through a pull request. Do not commit directly to `main`.**

### 1. Create a branch

Branch off `main` and use a descriptive name:

```bash
git checkout main
git pull origin main
git checkout -b your-name/description-of-change
```

Examples:
- `alice/add-new-publication`
- `bob/update-people-photos`
- `fix/broken-seminar-link`

### 2. Make and preview your changes

Edit files in `content/`, `static/`, or `layouts/` as needed. Keep `hugo server` running to preview changes at [http://localhost:1313](http://localhost:1313) as you work.

### 3. Commit your changes

```bash
git add <files you changed>
git commit -m "Brief description of what changed"
```

Avoid `git add .` — it can accidentally include build artefacts or local config files.

### 4. Push your branch

```bash
git push origin your-name/description-of-change
```

### 5. Open a pull request

Go to the [GitHub repository](https://github.com/MathEXLab/mathexlab-website) and open a pull request from your branch targeting **`main`**.

- Write a short description of what you changed and why.
- Request a review from a maintainer before merging.
- Do not merge your own PR without approval.

---

## Common tasks

### Adding a team member

Create a new Markdown file under `content/people/` following the format of existing entries. Place their photo in `static/images/people/`.

TODO: Edit images to have coloured backgrounds

### Adding an alumnus

Add an entry to one of the groups of the `alumni` section of `content/people/index.md` (Former Research Fellows, Former PhD Students). Only `name` is required. The other fields are `url` (makes the name a link), `year` (year of leaving or graduating), `now` (present position), and `thesis` with `thesis_url` (title and link). A column appears once somebody has a value for it.

### Adding a publication

Add an entry to the relevant file under `static/all_publications.json`, or to scrape directly from Google Scholar, run `python scripts/scrape_google_scholar.py "<GOOGLE_SCHOLAR_ID>" START_YEAR` to scrape all papers by that author from starting year or later. Publications should deduplicate if they already exist.

Then give the paper its research area or areas in `data/publication_topics.yaml`, using the title exactly as it is in the JSON file. These tags drive the filter buttons on the Publications page; a paper without them appears under "All" only. The research areas themselves (their names and order) are defined at the top of the same file, together with the picture and the short description that each area has on the home page. A description is laid over the picture on hover, so keep it to about 250 characters. The pictures are figures from the lab's papers; the paper and figure are noted under `source` in the data file, with a short form under `credit` that is printed in small grey type under the name, and cut figures are kept in `static/images/areas/`. A picture is shown whole inside a white margin, in a frame three units wide and two high, the same for every area; the plates all have one size, and one or two that are left over in the last row stand in the middle of it. An area without a picture shows its description in the frame instead.

### Adding a software package

The packages are shown in groups (Forecasting, Data Analysis). Add an entry under `packages` of the group it belongs to in `content/software/index.md` (name, summary, language, license, repo, papers). A new group is a new entry under `groups` with a `title` and its own `packages`. For its icon, put an SVG file in `static/images/software/` and name it under `icon`; the existing ones are 48 by 48 units, dark lines two units thick, with one element in the lab blue (`#1c02c3`) and one in the lab orange (`#f06c21`).

The page shows each package by its logo: the icon's drawing in white on a blue hexagon (the shape of the lab's emblem), the name of the package and "MathEXLab" under it. To make the logo, add the package to `PACKAGES` in `scripts/software_logos/make_logos.py`, run `python3 scripts/software_logos/make_logos.py`, and name the new file (`static/images/software/<name>-logo.svg`) under `logo`. With `--repos OUT` the script also writes `logo.svg` and `logo-dark.svg` for the README of each code repository. A package with `icon` and no `logo` shows the icon above its name.

### Changing the picture of a research area

The pictures on the home page are made as one set, so that they fit their boxes and have the same lettering. All plates have the same box. Its frame is three by two, and wider only on small tablets, where there is one plate in a row, so each picture comes in two files:

| Key in `data/publication_topics.yaml` | Size | Used for | Letters |
|---|---|---|---|
| `image` | 1200 x 760 | rows of three or two plates, and phones | 46 px |
| `image_wide` | 1500 x 600 | one plate in a row, on small tablets | 36 px |

Only `image` is needed; where `image_wide` is missing, `image` is shown in its place, smaller. (`image_band`, 1840 x 552, is still made by the script and named in the data file, but no layout uses it at present.)

To change the five existing pictures, edit `scripts/area_pictures/make_area_pictures.py` and run it (it needs Pillow, numpy, scipy and matplotlib):

```bash
cd scripts/area_pictures
python3 make_area_pictures.py --src sources --font LibreFranklin-Medium.ttf --out ../../static/images/areas
```

For a new picture made by hand, keep to the same rules: a white background, the picture centred with a small even margin, the two colours of the site (blue `#1c02c3`, orange `#f06c21`), and letters in Libre Franklin Medium at the sizes above. Give the paper it comes from under `source` and `credit`.

### Updating the news on the home page

The last row of the home page, "Latest News", is the `news` block in the front matter of `content/_index.md`.

`posts` are the LinkedIn posts, newest first; the first three are shown, small, in one row. Only posts of the two accounts listed under `accounts` are shown: the lab's page (`mathexlab`) and the principal investigator's profile (`gianmarco`). Do not add posts of other accounts.

To add a post: on LinkedIn open the "..." menu of the post and choose "Embed this post". Copy the address that follows `src=` in the code that LinkedIn offers and add an entry at the top of the list:

```yaml
    - from: "mathexlab"        # or "gianmarco"
      embed: "https://www.linkedin.com/embed/feed/update/urn:li:share:0000000000000000000"
```

`link` is optional (the address that "View on LinkedIn" opens, if it should differ from the post itself). An entry whose `from` is missing or names another account is left out, and `hugo` prints a warning. LinkedIn offers no feed that a site can read by itself, so this list is kept by hand.

`follow` is the row of links under the posts (the two LinkedIn accounts and the lab's YouTube channel). Videos are not shown on the home page.

### Adding a position or seminar

Create a new Markdown file under `content/positions/` or `content/seminars/` following existing examples. A new position also needs an entry in `content/positions/_index.md`, which is what the Contact page lists. Keep that entry short: title, status, one or two sentences in `role`, and the links. The details belong on the page of the position.

### Adding or changing a picture

Put the picture in `static/images/` at its full size, as before, and name it in the page. Nothing else is needed: when the site is built, Hugo makes smaller copies of every picture (WebP, at the sizes the pages show them) and each visitor's screen gets the copy it needs. The files in `static/` are never changed.

- The first build after pictures change takes longer (about half a minute for all of them). Later builds reuse the copies.
- A picture with a colour profile (Display P3, which Keynote and recent phones write) looks duller in Hugo's copies, because Hugo drops the profile. The banner of the home page is such a picture. Make its copies with `python3 scripts/webp_copies.py static/main.001/main_colored_bw.001.png 1920`; the site uses the copies it finds beside a picture. Do the same after replacing the banner.
- The templates call `layouts/partials/picture.html` for every picture. A new template should do the same; `widths` and `sizes` say how wide the picture is shown.

### Updating site configuration

Global settings (site title, theme colour, social links) are in [hugo.toml](hugo.toml). Custom CSS is in [static/css/custom.css](static/css/custom.css).

Visits to the public site are counted with GoatCounter (no cookies, nothing shown on the pages). The site code is `goatcounter` in `hugo.toml`; leave it empty to stop counting. Local previews are not counted.

---

## Deployment

Merging to `main` triggers deployment to [www.mathexlab.com](https://www.mathexlab.com). Do not push directly to `main`.
