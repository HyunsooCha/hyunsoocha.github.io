# hyunsoocha.github.io

- Borrowed a template from keunhong.github.io and modified it
- Thank you very much for sharing the awesome template.

## Structure

- `index.html` is the homepage and `cv/index.html` is the web CV. They share `_includes/`.
- [Software & Models](https://hyunsoocha.github.io/#software) on Home is for standalone releases.
  List a paper project once in Publications and put its extra weights or data links under `resources`.
  The profile links to each section immediately above Research interests.
- Every `_data/software.yml` entry must include a diagram, image or video. Provide a 720 px wide
  `media/<id>.webp`, its `image_height` and meaningful `alt` text. For video, also provide
  `media/<id>.mp4`, set `video: true` and use the WebP as the poster. Check with
  `ruby scripts/check_software.rb`. Both sections use `_includes/teaser.html` to show the
  poster at rest and loop the muted preview while the pointer is over it. Keep native controls
  out of the preview. Set `themed: true` to pair a light poster and video with
  `<id>-dark.webp` and `<id>-dark.mp4`. The poster, preview and direct link follow the page theme.
  Rebuild MAGI-2 with `python3 scripts/magi_teaser.py` (Pillow, FontTools, Brotli and FFmpeg).
  The renderer reads the site fonts and CSS palette directly.
- `_data/publications.yml`, `authors.yml` and `experience.yml` feed both pages. `news.yml`
  feeds the homepage, and `cv.yml` holds the facts that only the CV shows.
- `scripts/teaser.sh <id> <image> [video]` makes the light teaser files in `media/` for the
  paper with that `id`. Set `image_height`, and `video: true` when there is a video.
- `scripts/check_cv.py` compares the served web CV with the PDF word by word and fails when
  they differ. Run it after every CV change.
- `images/` keeps files that other sites or the project pages load directly:
  `durian.mp4`, `pegasus.mp4`, `pegasus.jpeg`, `perse.mp4`, `vanast.mp4` and `hs_logo.svg`.
  Do not delete or rename them.
- `durian/`, `vanast/`, `perse/` and `pegasus/` are the project pages. They share the homepage styles and
  `_layouts/project.html`, which takes the title, venue, award and authors from `_data/publications.yml`.
  Each `index.html` holds only what is its own: teaser, summary, links, BibTeX and credits in the front
  matter, and the result sections below it.
- `_includes/project/` holds the parts of those pages: `video.html` (first frame as a lazy image, video fetched
  only on screen), `results.html` (a heading with numbered steps above a row of videos), `slider.html`
  (interpolation slider), `meta.html` (link preview), `project.css` and `project.js`.
- The `Projects` menu and `More projects` list every publication whose `project_page` is on this site.
- A new project page needs its entry in `_data/publications.yml`, a folder with `index.html`, and
  `static/images/preview.jpg` (1200 x 630) for link previews.
- `scripts/project_video.sh <original> <output without extension>` makes the AV1 file, the H.264
  fallback and the first-frame image that `video.html` expects.
- `durian/`, `vanast/` and `perse/` keep the old addresses of their `.mp4` and `.m4v` files. The Vanast
  repository links to `vanast/static/images/teaser/teaser.m4v`.
- Icons are inline SVG from [Font Awesome Free 5.15.1](https://fontawesome.com/license/free)
  (CC BY 4.0), [Academicons](https://jpswalsh.github.io/academicons/) (SIL OFL 1.1) and
  [Simple Icons](https://simpleicons.org) (CC0, Hugging Face logo).
- `_includes/project/link-icon.html` picks the icon of a project page link by its `name`: `Paper`, `arXiv`, `OpenReview`,
  `Video`, `Code` or `Demo`. Add a case there for a new name.

## Career updates

The editable CV lives in `~/GitHub/Writing/career/cv`. The web CV and the PDF show the same facts.
Follow the [shared CV and homepage synchronization policy](~/Agents/writing/career.md)
for every CV or homepage career update. It owns the requirements for keeping
career facts, the web CV and the downloadable CV synchronized across both repositories.

# License

Note that license below is the same as keunhong.github.io's one.

<a rel="license" href="http://creativecommons.org/licenses/by-sa/4.0/"><img alt="Creative Commons License" style="border-width:0" src="https://i.creativecommons.org/l/by-sa/4.0/88x31.png" /></a><br />This work is licensed under a <a rel="license" href="http://creativecommons.org/licenses/by-sa/4.0/">Creative Commons Attribution-ShareAlike 4.0 International License</a>.


## Issues

Use [GitHub Issues](https://github.com/HyunsooCha/hyunsoocha.github.io/issues) to report bugs and track project work.
