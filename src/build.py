# -*- coding: utf-8 -*-
import os, json, html

SITE = {
    "name": "TMBTP Guides",
    "tag": "AliExpress au Maroc",
    "base": "https://aliexpress.tmbtpstudio.com",
}

MITGO = '<meta name="mitgo-verification" content="4c6125c0-e429-4571-8c62-7504318bca75">'

NAV = [("/", "Accueil"),
       ("/guide-aliexpress-maroc.html", "Guide complet"),
       ("/douane-aliexpress-maroc.html", "Douane"),
       ("/livraison-aliexpress-maroc.html", "Livraison"),
       ("/payer-aliexpress-maroc.html", "Paiement"),
       ("/comparateur-ecouteurs.html", "Écouteurs"),
       ("/comparateur-telephones.html", "Prix téléphones"),
       ("/prix-un-seul-marchand.html", "Prix constatés")]

CSS = """*{box-sizing:border-box}
:root{--fg:#1b1b1f;--mut:#5b5b66;--bg:#fff;--line:#e6e6ec;--accent:#c2410c;--soft:#faf7f4}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
a{color:var(--accent)}
.w{max-width:760px;margin:0 auto;padding:0 20px}
header{border-bottom:1px solid var(--line);background:var(--soft)}
header .w{display:flex;flex-wrap:wrap;align-items:center;gap:12px;padding-top:14px;padding-bottom:14px}
.logo{margin:0;font-weight:700;font-size:17px;letter-spacing:-.01em}
.logo a{color:var(--fg);text-decoration:none}
nav{display:flex;flex-wrap:wrap;gap:14px;font-size:14px}
nav a{color:var(--mut);text-decoration:none}
nav a:hover{color:var(--accent)}
main{padding:28px 0 56px}
h1{font-size:30px;line-height:1.25;letter-spacing:-.02em;margin:.2em 0 .5em}
h2{font-size:22px;line-height:1.3;margin:1.8em 0 .5em;letter-spacing:-.01em}
h3{font-size:18px;margin:1.4em 0 .4em}
p,li{color:var(--fg)}
ul,ol{padding-left:22px}
li{margin:.35em 0}
.mut{color:var(--mut)}
.small{font-size:14px}
.note{background:var(--soft);border-left:3px solid var(--accent);padding:14px 16px;margin:22px 0;font-size:16px}
.grid{display:grid;grid-template-columns:1fr;gap:14px;margin:22px 0}
@media(min-width:640px){.grid{grid-template-columns:1fr 1fr}}
.grid a{display:block;border:1px solid var(--line);border-radius:10px;padding:16px;text-decoration:none;color:var(--fg)}
.grid a:hover{border-color:var(--accent)}
.grid a b{display:block;margin-bottom:6px;font-size:16px}
.grid a span{color:var(--mut);font-size:14px;line-height:1.5}
table{width:100%;border-collapse:collapse;margin:20px 0;font-size:15px}
th,td{text-align:left;padding:9px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{background:var(--soft);font-weight:600}
footer{border-top:1px solid var(--line);padding:24px 0 40px;color:var(--mut);font-size:14px}
footer a{color:var(--mut)}
.toc{border:1px solid var(--line);border-radius:10px;padding:14px 18px;margin:22px 0;font-size:15px}
.toc b{display:block;margin-bottom:6px}
.toc a{display:block;padding:3px 0}
.aff{background:var(--soft);border:1px solid var(--line);border-left:4px solid var(--accent);padding:16px 18px;margin:26px 0;font-size:16px}
.aff h2{font-size:20px;margin:0 0 8px}
.aff .small{font-size:13px;color:var(--mut);margin:8px 0 0}
.aff a.btn{display:inline-block;background:var(--accent);color:#fff;border:0;border-radius:8px;padding:11px 16px;font-weight:600;text-decoration:none;margin:6px 0}

"""


def aff_block(cta, dest, subid="guides"):
    from urllib.parse import quote
    url = ("https://rzekl.com/g/1e8d114494a0ebaf6e2316525dc3e8/?ulp=%s&subid=%s"
           % (quote(dest, safe=""), subid))
    return ('<aside class="aff"><h2>Voir sur AliExpress</h2>'
            '<p>Les pages produit d\'AliExpress changent de prix tous les jours et le choix dépend du vendeur : '
            'le plus sûr est de partir de la recherche et de vérifier la fiche avant de commander.</p>'
            '<p><a class="btn" href="' + url + '" rel="sponsored nofollow noopener" target="_blank">'
            + cta + '</a></p>'
            '<p class="small">Lien affilié : si vous achetez après avoir cliqué, AliExpress nous verse une commission. '
            'Le prix que vous payez ne change pas, et aucun vendeur ne paie pour figurer dans nos guides. '
            'Depuis le 1<sup>er</sup> juillet 2022, tout achat en ligne est taxé à l\'importation au Maroc, '
            'quelle que soit la valeur du colis (<a href="/douane-aliexpress-maroc.html">le détail</a>).</p>'
            '</aside>')

def page(slug, title, desc, h1, body, extra_head=""):
    canon = SITE["base"] + ("/" if slug == "index" else "/" + slug + ".html")
    nav = "".join('<a href="%s">%s</a>' % (h, t) for h, t in NAV)
    doc = """<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canon}">
{mitgo}
<link rel="stylesheet" href="/style.css">
{extra}<script data-goatcounter="https://tmbtpstudio.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</head><body>
<header><div class="w"><p class="logo"><a href="/">{name}</a> <span class="mut small">· {tag}</span></p><nav>{nav}</nav></div></header>
<main class="w"><h1>{h1}</h1>
{body}
</main>
<footer><div class="w"><p>{name}, {tag}. Guides écrits pour les acheteurs au Maroc. <a href="/affiliation.html">Transparence et contact</a>.</p></div></footer>
<script>
(function(){{var t=document.querySelector('time[datetime]');if(!t)return;
var d=new Date(t.getAttribute('datetime')+'T12:00:00');
var days=Math.floor((Date.now()-d.getTime())/864e5);
if(days>2){{var b=document.createElement('div');
b.setAttribute('role','alert');
b.setAttribute('style','background:#fde68a;border-bottom:1px solid #d97706;padding:10px 20px;font:14px/1.5 system-ui,-apple-system,sans-serif;color:#7c2d12');
b.textContent='Attention : les prix affich\u00e9s sur cette page datent de '+days+' jours. Le relev\u00e9 automatique ne tourne plus. V\u00e9rifiez le prix sur la fiche du marchand avant de commander.';
document.body.insertBefore(b,document.body.firstChild);}}}})();
</script>
</body></html>
""".format(title=html.escape(title), desc=html.escape(desc), canon=canon, extra=extra_head,
           mitgo=MITGO,
           name=SITE["name"], tag=SITE["tag"], nav=nav, h1=h1, body=body)
    return doc

def write(outdir, slug, doc):
    fn = "index.html" if slug == "index" else slug + ".html"
    with open(os.path.join(outdir, fn), "w", encoding="utf-8") as f:
        f.write(doc)
