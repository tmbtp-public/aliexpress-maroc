# -*- coding: utf-8 -*-
import os, re, sys
exec(open('build.py', encoding='utf-8').read())
exec(open('part1.py', encoding='utf-8').read())
exec(open('part2.py', encoding='utf-8').read())
exec(open('part3a.py', encoding='utf-8').read())
exec(open('part3b.py', encoding='utf-8').read())
exec(open('part5.py', encoding='utf-8').read())
exec(open('part6.py', encoding='utf-8').read())
exec(open('part7.py', encoding='utf-8').read())
PAGES = P1 + P2 + P3A + P3B + P5 + P6 + P7
out = 'dist'
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'style.css'), 'w', encoding='utf-8').write(CSS)
slugs = [p['slug'] for p in PAGES]
for p in PAGES:
    body = p['body'] + (aff_block(*p['aff']) if p.get('aff') else '')
    write(out, p['slug'], page(p['slug'], p['title'], p['desc'], p['h1'], body))
# sitemap
urls = []
for s in slugs:
    loc = SITE['base'] + ('/' if s == 'index' else '/' + s + '.html')
    urls.append('  <url><loc>%s</loc></url>' % loc)
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + '\n</urlset>\n'
open(os.path.join(out, 'sitemap.xml'), 'w', encoding='utf-8').write(sm)
open(os.path.join(out, 'robots.txt'), 'w', encoding='utf-8').write("User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n" % SITE['base'])
open(os.path.join(out, 'CNAME'), 'w', encoding='utf-8').write("aliexpress.tmbtpstudio.com\n")
print("pages:", len(PAGES))
# link check
missing = []
for p in PAGES:
    body = p['body']
    for href in re.findall(r'href="(/[^"#]*)"', body):
        s = href.strip('/').replace('.html', '')
        if s and s not in slugs:
            missing.append((p['slug'], href))
print("broken internal links:", missing)
# word counts
for p in PAGES:
    txt = re.sub(r'<[^>]+>', ' ', p['body'])
    print("%-40s %5d words" % (p['slug'], len(txt.split())))
