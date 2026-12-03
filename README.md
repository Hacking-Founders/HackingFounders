# Hacking Founders Podcast website

The website for [hackingfounders.com](https://www.hackingfounders.com), rebuilt from WordPress as a simple static site hosted free on GitHub Pages.

## How it works

You edit text files. When you push them to GitHub, GitHub rebuilds the site and publishes it within about a minute. There is no WordPress, no plugins to update and no database.

| To change... | Edit this |
|---|---|
| Home page text, hosts, supporters, podcast links | `site.yml` |
| An episode page | the matching file in `content/episodes/` |
| Terms & Conditions | `content/pages/terms-and-conditions.html` |
| Images | the `uploads/` folder |

## Add a new episode

1. Copy `content/episode-template.md` into `content/episodes/` and rename it, for example `2026-12-15-jane-doe.md`.
2. Fill in the details at the top (title, date, web address, Spotify / Apple / YouTube links) and the guest text below.
3. Add the cover image to `uploads/` and put its path in `cover:`.
4. Commit and push. Done.

You can do all of this on github.com in the browser, or ask Claude Code to do it for you.

## Preview on your computer

```
pip install -r requirements.txt
python3 build.py --serve
```

Then open http://localhost:8000.

## First-time publishing

See `SETUP_FOR_CLAUDE_CODE.md`.
