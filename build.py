#!/usr/bin/env python3
"""Build the Hacking Founders website into the _site folder.

    pip install -r requirements.txt
    python build.py                 # build _site/
    python build.py --drafts        # also build episodes marked published: false
    python build.py --serve         # build, then preview at http://localhost:8000

Content lives in:
    site.yml                 home page text, links, settings
    content/episodes/*.md    one file per episode (settings at the top, text below in
                             Markdown or HTML)
    content/pages/*.html     other pages (Terms & Conditions)
    uploads/                 images (same folders as the old WordPress media library)
"""
import argparse, datetime as dt, html, json, re, shutil, sys, urllib.parse
from pathlib import Path

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT = Path(__file__).parent
OUT = ROOT / '_site'


def read_doc(path):
    """Split a file into (settings dict, body text)."""
    text = path.read_text(encoding='utf-8')
    m = re.match(r'^---\s*\n(.*?)\n---\s*\n?(.*)$', text, re.S)
    if not m:
        sys.exit(f'{path}: missing the --- settings block at the top')
    meta = yaml.safe_load(m.group(1)) or {}
    return meta, m.group(2)


def url_for(slug):
    return urllib.parse.quote(slug, safe='-_.~') + '/'


def build(drafts=False, base_path=''):
    site = yaml.safe_load((ROOT / 'site.yml').read_text(encoding='utf-8'))
    site['url'] = site['url'].rstrip('/')
    env = Environment(loader=FileSystemLoader(ROOT / 'templates'), autoescape=True,
                      undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True)
    build_id = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%d%H%M')
    problems = []

    # ---- episodes
    episodes = []
    for f in sorted((ROOT / 'content' / 'episodes').glob('*.md')):
        if f.name.startswith('_'):
            continue
        meta, body = read_doc(f)
        for key in ('title', 'slug', 'date', 'cover'):
            if not meta.get(key):
                sys.exit(f'{f.name}: "{key}" is missing')
        if not meta.get('published', True) and not drafts:
            continue
        meta.setdefault('subtitle', '')
        meta.setdefault('thumbnail', meta['cover'])
        meta.setdefault('seo_title', '')
        meta.setdefault('description', '')
        meta['listen'] = {k: (meta.get('listen') or {}).get(k) or site['show_listen'][k]
                          for k in ('spotify', 'apple', 'youtube')}
        meta['date'] = str(meta['date'])
        meta['body'] = markdown.markdown(body, extensions=['extra'])
        meta['url'] = url_for(meta['slug'])
        meta['file'] = f.name
        episodes.append(meta)
    episodes.sort(key=lambda e: e['date'], reverse=True)

    slugs = [e['slug'] for e in episodes]
    dupes = {s for s in slugs if slugs.count(s) > 1}
    if dupes:
        sys.exit(f'Two episodes share the same slug: {", ".join(dupes)}')

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    def write(rel, content):
        p = OUT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding='utf-8')

    def common(root, rel_url, title, description, og_image):
        return dict(site=site, root=root, build_id=build_id, page_title=title,
                    page_description=description, canonical=f"{site['url']}/{rel_url}",
                    og_image=og_image)

    def abs_img(p):
        return f"{site['url']}/{urllib.parse.quote(p)}"

    # ---- home
    tpl = env.get_template('home.html')
    write('index.html', tpl.render(
        **common('', '', f"{site['title']} - {site['tagline']}", site['description'],
                 f"{site['url']}/assets/img/og-default.jpg"),
        latest=episodes[:site.get('latest_count', 20)]))

    # ---- episode pages
    tpl = env.get_template('episode.html')
    for ep in episodes:
        others = [e for e in episodes if e['slug'] != ep['slug']][:3]
        title = (ep['seo_title'] or ep['title']) + ' - ' + site['title']
        desc = ep['description'] or re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', ep['body']))).strip()[:155]
        schema = {
            '@context': 'https://schema.org', '@type': 'PodcastEpisode',
            'name': ep['title'], 'description': desc,
            'url': f"{site['url']}/{ep['url']}", 'image': abs_img(ep['thumbnail']),
            'datePublished': ep['date'][:10],
            'partOfSeries': {'@type': 'PodcastSeries', 'name': site['title'], 'url': site['url'] + '/'},
            'sameAs': [u for u in ep['listen'].values() if u],
        }
        write(f"{ep['slug']}/index.html", tpl.render(
            **common('../', ep['url'], title, desc, abs_img(ep['thumbnail'])),
            og_type='article', ep=ep, more=others,
            schema=json.dumps(schema, ensure_ascii=False).replace('</', '<\\/')))

    # ---- other pages
    tpl = env.get_template('page.html')
    for f in sorted((ROOT / 'content' / 'pages').glob('*.html')):
        meta, body = read_doc(f)
        meta['body'] = body
        write(f"{meta['slug']}/index.html", tpl.render(
            **common('../', url_for(meta['slug']), f"{meta['title']} - {site['title']}",
                     meta.get('description', site['description']), f"{site['url']}/assets/img/og-default.jpg"),
            pg=meta))

    # ---- 404 (served at any depth, so it uses the site's base path)
    base = (base_path.rstrip('/') + '/') if base_path else '/'
    write('404.html', env.get_template('404.html').render(
        **common(base, '404.html', f"Page not found - {site['title']}", site['description'],
                 f"{site['url']}/assets/img/og-default.jpg")))

    # ---- old WordPress address that has no page of its own
    redirect = '<!DOCTYPE html><meta charset="utf-8"><title>Redirecting</title>' \
               '<meta http-equiv="refresh" content="0; url=../../#latest-episodes">' \
               '<link rel="canonical" href="{0}/"><a href="../../#latest-episodes">Episodes</a>'
    write('category/podcast/index.html', redirect.format(site['url']))

    # ---- sitemap, robots
    today = dt.date.today().isoformat()
    urls = [(f"{site['url']}/", today)] + [(f"{site['url']}/{e['url']}", e['date'][:10]) for e in episodes] \
        + [(f"{site['url']}/terms-and-conditions/", today)]
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + ''.join(f'  <url><loc>{html.escape(u)}</loc><lastmod>{d}</lastmod></url>\n' for u, d in urls)
          + '</urlset>\n')
    write('robots.txt', f"User-agent: *\nAllow: /\nSitemap: {site['url']}/sitemap.xml\n")
    (OUT / '.nojekyll').write_text('')

    # ---- files
    shutil.copytree(ROOT / 'static', OUT / 'assets')
    if (ROOT / 'uploads').exists():
        shutil.copytree(ROOT / 'uploads', OUT / 'uploads')

    # ---- check every image the pages point to exists
    needed = set()
    for page in OUT.rglob('*.html'):
        for ref in re.findall(r'(?:src|href)="(?:\.\./|/)?(uploads/[^"?#]+)"', page.read_text(encoding='utf-8')):
            needed.add(urllib.parse.unquote(ref))
    for ref in re.findall(r'url\("\.\./\.\./(uploads/[^")]+)"\)', (ROOT / 'static/css/style.css').read_text()):
        needed.add(ref)
    missing = sorted(n for n in needed if not (OUT / n).exists())
    if missing:
        problems.append(f'{len(missing)} image(s) missing from uploads/ (run: python fetch_media.py):\n    '
                        + '\n    '.join(missing))

    print(f'Built {len(episodes)} episodes + home + terms into {OUT}')
    for p in problems:
        print('WARNING:', p)
    return not problems


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--drafts', action='store_true', help='include episodes with published: false')
    ap.add_argument('--base-path', default='', help='set by GitHub Actions when the site lives in a sub-folder')
    ap.add_argument('--strict', action='store_true', help='fail if any image is missing')
    ap.add_argument('--serve', action='store_true', help='preview at http://localhost:8000 after building')
    a = ap.parse_args()
    ok = build(drafts=a.drafts, base_path=a.base_path)
    if a.strict and not ok:
        sys.exit(1)
    if a.serve:
        import functools, http.server
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        print('Preview: http://localhost:8000  (Ctrl+C to stop)')
        http.server.ThreadingHTTPServer(('127.0.0.1', 8000), handler).serve_forever()
