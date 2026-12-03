# Hacking Founders website

Static rebuild of hackingfounders.com (was WordPress). GitHub Actions builds it with `build.py` and publishes to GitHub Pages on every push to `main`.
First-time publishing steps are in `SETUP_FOR_CLAUDE_CODE.md`.

## Where things live

- `site.yml`: all home page text, host cards, supporters, podcast links, analytics ID, contact form key.
- `content/episodes/*.md`: one file per episode. Settings block at the top, guest text below (Markdown or HTML).
- `content/episode-template.md`: copy this to start a new episode.
- `content/pages/terms-and-conditions.html`: legal page.
- `uploads/`: images, in the same YYYY/MM folders WordPress used. Keep that pattern for new images.
- `templates/`: page layouts (Jinja2). `static/css/style.css` and `static/js/main.js` for look and behaviour.
- `_site/`: build output. Never edit or commit it.

## Commands

```
pip install -r requirements.txt
python3 build.py --strict     # build into _site/, fails if an image is missing
python3 build.py --serve      # build and preview at http://localhost:8000
python3 build.py --drafts     # include episodes with published: false
```

## Adding a new episode

1. Copy `content/episode-template.md` to `content/episodes/YYYY-MM-DD-guest-name.md`.
2. Fill in title, date, slug, the three listen links and the text. The newest date shows first in the home carousel.
3. Put the cover image (16:9, about 1024x576) in `uploads/YYYY/MM/` and point `cover:` at it.
4. Run `python3 build.py --strict`, preview, then commit and push. The site updates in about a minute.

If Tamara gives you guest text from her "Hacking Founders guest intro" work, turn it into this episode file.

## Rules

- Never change an existing episode's `slug`: it is the page address and is already shared on social media and podcast apps.
- Keep `published: false` for episodes that are not out yet.
- Ask Tamara before changing DNS, GitHub Pages settings, or force-pushing.
