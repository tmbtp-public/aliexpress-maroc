# -*- coding: utf-8 -*-
"""Pages comparateur telephones, generees depuis les instantanes de /tmp/site/prices."""
import datetime, zoneinfo, glob, json, os, re

P6 = []

DATE_FR = {'01': 'janvier', '02': 'février', '03': 'mars', '04': 'avril', '05': 'mai', '06': 'juin',
           '07': 'juillet', '08': 'août', '09': 'septembre', '10': 'octobre', '11': 'novembre', '12': 'décembre'}
MERCHANT_SLUG = {'Aymen Store': 'aymen-store', 'eZone': 'ezone'}
ALLOWED = ('Aymen Store', 'eZone')


def fr_date(d):
    y, m, dd = d.split('-')
    return '%d %s %s' % (int(dd), DATE_FR[m], y)


def fr_hour(h):
    hh, mm = h.split(':')
    return '%sh%s' % (hh, mm)


def money(v):
    s = ('%.2f' % v).replace('.', ',')
    return s[:-3] if s.endswith(',00') else s


def fr_num(v):
    ent, _, dec = money(v).partition(',')
    out = ''
    while len(ent) > 3:
        out = '\u00a0' + ent[-3:] + out
        ent = ent[:-3]
    return ent + out + (',' + dec if dec else '')


def stock_state(value):
    """Classify only explicit stock language; unknown states never imply availability."""
    text = re.sub(r'\s+', ' ', str(value or '')).strip().casefold()
    compact = re.sub(r'[^a-z0-9]', '', text)
    if any(marker in text for marker in ('rupture', 'indisponible', 'non disponible', 'unavailable', 'not available', 'out of stock')) or 'outofstock' in compact:
        return 'out'
    if 'backorder' in compact or 'back order' in text or 'sur commande' in text:
        return 'order'
    if any(marker in text for marker in ('en stock', 'in stock', 'available')) or 'instock' in compact or 'disponible' in text:
        return 'in'
    return 'unknown'


def availability_note(offers, missing):
    if missing:
        names = ', '.join(missing)
        return ('<p>Aucun prix n’a été relevé chez %s pour ce modèle; cela ne permet pas de conclure sur son stock. '
                'Aucun modèle de remplacement n’est utilisé.</p>' % names)

    states = [(o.get('merchant', 'Marchand'), stock_state(o.get('stock'))) for o in offers]
    if states and all(state == 'in' for _, state in states):
        return '<p>Les fiches signalaient le modèle exact en stock au moment du relevé indiqué dans chaque ligne.</p>'
    if states and all(state == 'out' for _, state in states):
        return ('<p>Les fiches signalaient le modèle exact en rupture de stock au moment du relevé indiqué dans chaque ligne. '
                'Un prix affiché ne garantit pas la disponibilité.</p>')

    labels = {'in': 'en stock', 'out': 'en rupture de stock', 'order': 'sur commande, stock immédiat non confirmé',
              'unknown': 'stock non confirmé'}
    details = '; '.join('%s : %s' % (merchant, labels[state]) for merchant, state in states)
    return ('<p>Disponibilité indiquée par chaque fiche au moment du relevé : %s. '
            'Un prix affiché ne garantit pas la disponibilité.</p>' % details)


PRICES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prices')


def load_all():
    """Instantanes du dossier prices, filtres sur les marchands autorises a la publication.
    Les instantanes Jumia restent dans le depot comme trace, sans etre publies."""
    out = []
    for f in sorted(glob.glob(os.path.join(PRICES_DIR, '*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        d['offers'] = [o for o in d['offers'] if o.get('merchant') in ALLOWED]
        if d['offers']:
            out.append(d)
    return out


SKUS = load_all()


def is_fresh(o):
    read_at = o.get('read_at') or ''
    read_date = read_at.split()[0] if read_at else ''
    today = datetime.datetime.now(zoneinfo.ZoneInfo('Africa/Casablanca')).strftime('%Y-%m-%d')
    return bool(read_date == today and not o.get('stale'))


def row(o):
    stock = o.get('stock') or 'non publié'
    extra = ''
    if o.get('seller'):
        extra = ' <span class="mut small">(vendeur %s)</span>' % o['seller']
    if o.get('variant_note'):
        extra += ' <span class="mut small">(prix unique affiché, pas de sélecteur de capacité)</span>'
    before = ''
    if o.get('price_before'):
        before = ' <span class="mut small">au lieu de %s DH</span>' % fr_num(o['price_before'])
    read_at = o.get('read_at') or ''
    if read_at:
        read_date, read_hour = read_at.split()[:2]
        read_label = '%s à %s' % (fr_date(read_date), fr_hour(read_hour))
        stale = not is_fresh(o)
    else:
        read_label, stale = 'date inconnue', True
    if stale:
        read_label += '<br><span class="mut small">(ancien prix, non vérifié aujourd’hui)</span>'
    return ('<tr><td><b>%s</b>%s</td><td style="white-space:nowrap"><b>%s DH</b>%s</td><td>%s</td>'
            '<td>%s</td>'
            '<td style="white-space:nowrap"><a href="%s" rel="nofollow noopener">Voir la fiche</a></td></tr>'
            % (o['merchant'], extra, fr_num(o['price']), before, stock, read_label, o['url']))



METHOD = """
<h2>Comment ce prix a été relevé</h2>
<ol>
<li><b>Un robot identifié, une requête par fiche.</b> La lecture est faite par un programme qui se présente comme <code>TMBTP-PriceBot/1.0</code>, avec une adresse de contact, une seule requête par fiche produit et par jour, quelle que soit la capacité demandée. Aucune page de recherche n'est ouverte : la fiche produit est lue directement.</li>
<li><b>Le prix lu est celui que le marchand publie.</b> Chez eZone, il vient des données structurées de la fiche (JSON-LD), recoupées avec le prix affiché à l'écran. Aymen Store ne publie pas le prix de chaque capacité en données structurées : le prix est lu dans son tableau « prix par capacité » et dans le prix affiché, qui doivent donner le même montant.</li>
<li><b>Aucune substitution.</b> Le modèle et la capacité comparés sont ceux du titre. Une version Max, une capacité supérieure ou un appareil reconditionné n'est jamais mis à la place.</li>
<li><b>Un marchand qui bloque la lecture est écarté.</b> Electroplanet et Marjane répondent 403 à la lecture de leur robots.txt, iStyle est derrière une protection Cloudflare, ElectroMall est injoignable. Ces quatre boutiques ne figurent pas ici et ne seront pas contournées.</li>
<li><b>Jumia a été retiré, et pas pour un problème technique.</b> Ses conditions d'utilisation interdisent la collecte de données systématique ou automatisée sans accord écrit exprès, et l'accès au site par tout robot sauf pour l'indexation des moteurs de recherche. Un robots.txt qui laisse passer un robot ne vaut pas cet accord : les deux questions sont distinctes. Les prix Jumia relevés avant ce retrait ne sont plus publiés, et la collecte a été arrêtée dans le programme.</li>
<li><b>Liens simples.</b> Aucun lien de ces pages n'est affilié : aucun programme n'est encore actif. Si un lien le devient un jour, il sera signalé, et le prix affiché restera celui du marchand, sans commission ajoutée.</li>
</ol>
"""

PROMISE_ROWS = {
    'Aymen Store': ('Garantie officielle 1 an (mention « garantie officielle Apple 1 an » lue sur sa fiche iPhone)',
                    '1 à 3 jours partout au Maroc, gratuite dès 1 000 DH',
                    'Paiement à la livraison, commande aussi par WhatsApp',
                    'Boutique à Souk Ennajd, Casablanca'),
    'eZone': ('12 mois de garantie fabricant, retour 7 jours, remboursement sous 14 jours',
              '24 à 48 h partout au Maroc, gratuite dès 2 000 DH',
              'Paiement à la livraison, espèces partout, carte à Casablanca',
              'Pas de boutique : livraison à domicile'),
}


def promise_table(merchants=None):
    names = merchants or list(PROMISE_ROWS)
    rows = '\n'.join('<tr><td><b>%s</b></td>%s</tr>' % (m, ''.join('<td>%s</td>' % c for c in PROMISE_ROWS[m]))
                      for m in names if m in PROMISE_ROWS)
    return ('<div style="overflow-x:auto">\n<table>\n'
            '<tr><th>Marchand</th><th>Garantie annoncée</th><th>Livraison</th><th>Paiement</th><th>Boutique</th></tr>\n'
            '%s\n</table>\n</div>' % rows)


PROMISES = """
<h2>Ce que chaque marchand promet, d'après sa propre page</h2>
<p>À ces prix, ce n'est pas l'écart de quelques centaines de dirhams qui décide, mais ce que chaque boutique s'engage à faire après le paiement. Ces lignes reprennent ce que chaque marchand écrit lui-même sur son site, sans ajout de notre part.</p>
""" + promise_table() + """
<p class="small mut">Sources, relevées le 10 décembre 2026 : pages produit d'<a href="https://aymenstore.com/produit/iphone-18-pro/" rel="nofollow noopener">Aymen Store</a>, pages <a href="https://ezone.ma/livraison" rel="nofollow noopener">livraison</a>, <a href="https://ezone.ma/garantie-ezone" rel="nofollow noopener">garantie</a> et <a href="https://ezone.ma/politique-de-retour" rel="nofollow noopener">retours</a> d'eZone. Ces engagements peuvent changer : la page du marchand fait foi.</p>
"""

NOT_INCLUDED = """
<h2>Ce que ces prix ne comprennent pas</h2>
<ul>
<li><b>La livraison.</b> Aymen Store annonce la livraison gratuite partout au Maroc. eZone affiche ses frais au moment de la commande, gratuite dès 2 000 DH. Ces montants ne sont pas dans le tableau.</li>
<li><b>Les frais d'importation.</b> Aucun ici : les trois marchands livrent depuis un stock au Maroc. Ce serait différent pour un achat en Chine, comme l'explique notre page sur la <a href="/douane-aliexpress-maroc.html">douane</a>.</li>
<li><b>La garantie et le service.</b> Chaque marchand applique sa propre garantie, celle qui est annoncée dans le tableau des engagements plus haut.</li>
<li><b>Le coloris.</b> Le prix relevé est celui du coloris mis en avant par la fiche. Les autres coloris peuvent différer.</li>
<li><b>Les accessoires et la carte SIM.</b> Le téléphone seul, sans accessoire ni forfait.</li>
</ul>
"""


def product_page(d):
    offers = sorted([o for o in d['offers'] if o.get('ok') and o.get('price') is not None], key=lambda o: o['price'])
    display_offers = sorted(offers, key=lambda o: (not is_fresh(o), o['price']))
    fresh_offers = sorted([o for o in display_offers if is_fresh(o)], key=lambda o: o['price'])
    offers = fresh_offers if len(fresh_offers) >= 2 else display_offers

    if len(offers) < 2:
        return None
    collected = d['collected_at'].split()
    date_fr = fr_date(collected[0])
    hours = sorted(set(o['read_at'].split()[1] for o in (fresh_offers or display_offers)))
    hour_fr = fr_hour(hours[0]) if len(hours) == 1 else 'entre %s et %s' % (fr_hour(hours[0]), fr_hour(hours[-1]))
    cheap, dear = offers[0], offers[-1]
    spread = dear['price'] - cheap['price']
    pct = spread / cheap['price'] * 100
    missing = [m for m in ALLOWED if m not in [o['merchant'] for o in offers]]
    tls_dropped = sorted(set(o['merchant'] for o in d['offers'] if o.get('dropped') == 'tls'))
    tls_note = ''
    if tls_dropped:
        tls_note = ('<p><b>Marchand écarté pour certificat TLS non vérifiable : %s.</b> La lecture se fait avec une '
                    'vérification TLS normale. Un certificat invalide fait retirer le marchand, comme un blocage '
                    'robots : la ligne est absente plutôt que remplie avec un prix dont on ne peut pas prouver '
                    "l'origine.</p>" % ', '.join(tls_dropped))
    rows = '\n'.join(row(o) for o in display_offers)

    absent = availability_note(offers, missing)

    stale_names = sorted({o['merchant'] for o in display_offers if not is_fresh(o)})
    if stale_names and not missing:
        absent = '<p>Les prix affichés n’ont pas tous été relus à la même date; l’ancien prix est marqué.</p>'
    stale_note = ''
    if stale_names:
        stale_note = ('<p>Dernier prix connu chez %s : il reste affiché avec sa vraie date, mais n’a pas été vérifié aujourd’hui.</p>' % ', '.join(stale_names))
        absent += stale_note

    if len(offers) > 2:
        mid = 'Entre les deux, %s affiche %s DH, soit %s DH de plus que le moins cher.' % (
            offers[1]['merchant'], fr_num(offers[1]['price']), fr_num(offers[1]['price'] - cheap['price']))
    else:
        mid = ''

    flag = ''
    if pct >= 15:
        flag = ('<div class="note"><p><b>Écart inhabituel : %s %%.</b> Un écart de cette taille entre deux boutiques marocaines '
                'sur le même modèle mérite une vérification avant de commander : capacité exacte, état (neuf ou reconditionné), '
                'garantie annoncée et frais de livraison. Le prix publié est bien celui indiqué ci-dessus, relevé à l\'heure dite.</p></div>'
                % ('%.1f' % pct).replace('.', ','))

    old_mid = mid
    if len(fresh_offers) >= 2:
        mid = ('<h2>L’écart entre le moins cher et le plus cher</h2><p>Le prix le plus bas relevé est de <b>%s DH</b> chez <b>%s</b>. '
               'Le plus haut est de <b>%s DH</b> chez <b>%s</b>. L’écart est de <b>%s DH</b>, soit <b>%s %%</b>.</p><p>%s</p>%s' %
               (fr_num(cheap['price']), cheap['merchant'], fr_num(dear['price']), dear['merchant'],
                fr_num(spread), ('%.1f' % pct).replace('.', ','), old_mid, flag))
    else:
        mid = ('<h2>Pas de comparaison complète aujourd’hui</h2><p>%d prix ont été vérifiés aujourd’hui. '
               'Les anciennes lignes restent visibles avec leur date, mais ne sont pas traitées comme un prix actuel.</p>' % len(fresh_offers))

    body = """
<p>Les prix viennent directement des fiches des marchands. Chaque ligne indique sa date et son heure réelles. Les prix non revérifiés restent marqués comme anciens.</p>

<div class="note"><p><b>Dernier relevé du site : <time datetime="%(date_iso)s">%(date_fr)s</time>.</b> La date de chaque prix est indiquée dans sa propre ligne.</p></div>

<h2>Prix connus</h2>
<div style="overflow-x:auto">
<table>
<tr><th>Marchand</th><th>Prix TTC</th><th>Stock</th><th>Relevé</th><th>Lien</th></tr>
%(rows)s
</table>
</div>
<p class="small mut">Prix affichés par le marchand au moment du relevé, en dirhams, TTC. « TTC » veut dire que la TVA marocaine est incluse, comme sur toutes les boutiques en ligne du pays ; cela ne veut pas dire que la livraison est incluse.</p>
%(absent)s

%(mid)s
%(tls_note)s
%(promises)s
%(not_included)s
%(method)s

<h2>Pourquoi seulement ces marchands</h2>
<p>Un comparateur ne vaut que si les prix sont lisibles de façon automatique et si la boutique laisse un robot identifié lire ses fiches. Au Maroc, cette combinaison est rare : les grandes enseignes électroniques soit interdisent la lecture, soit la bloquent techniquement, et la plupart des petites boutiques ne publient pas de données de prix structurées. Les marchands de cette page sont ceux qui remplissent les deux conditions aujourd'hui. La liste est révisée à chaque cycle : une boutique qui bloque est retirée le jour même.</p>

<p class="small mut">Une erreur dans un prix ? <a href="/affiliation.html">Écrivez-nous</a> avec le modèle et l'heure du relevé : la ligne est vérifiée et corrigée, ou retirée. Retour à la <a href="/comparateur-telephones.html">liste des modèles comparés</a>.</p>
""" % dict(date_iso=collected[0], date_fr=date_fr, hour_fr=hour_fr, rows=rows,
           absent=absent,
           cheap_price=fr_num(cheap['price']), cheap_m=cheap['merchant'],
           dear_price=fr_num(dear['price']), dear_m=dear['merchant'],
           spread=fr_num(spread), pct_fr=('%.1f' % pct).replace('.', ','),
           mid=mid, flag=flag, tls_note=tls_note, promises=PROMISES, not_included=NOT_INCLUDED, method=METHOD)

    slug = 'comparateur-' + d['sku']
    return dict(slug=slug,
                title='%s : prix au Maroc chez %s marchands (relevé du %s)' % (d['label'], len(offers), date_fr),
                desc="Prix du %s au Maroc chez %s, relevés le %s à %s, heure du Maroc, avec la méthode de relevé et l'écart entre le moins cher et le plus cher." % (
                    d['label'], ' / '.join(o['merchant'] for o in offers), date_fr, hour_fr),
                h1='%s : le prix chez les marchands marocains' % d['label'],
                body=body)


PAGES = [p for p in (product_page(d) for d in SKUS) if p]
P6.extend(PAGES)

# ---- index ----
idx = []
for d in SKUS:
    known = [o for o in d['offers'] if o.get('ok') and o.get('price') is not None]
    if len(known) < 2:
        continue
    current = [o for o in known if is_fresh(o)]
    best = min(current or known, key=lambda o: o['price'])
    slug = 'comparateur-' + d['sku']
    read_date = best.get('read_at', '').split()[0]
    date_label = fr_date(read_date) if read_date else 'date inconnue'
    idx.append((d['label'], best['price'], best['merchant'], len(current), slug, date_label, not is_fresh(best)))
idx.sort(key=lambda x: x[1])
idx_rows = '\n'.join(
    '<tr><td><a href="/%s.html">%s</a></td><td style="white-space:nowrap">%s DH</td><td>%s</td><td>%d</td><td style="white-space:nowrap">%s%s</td></tr>'
    % (slug, label, fr_num(price), merchant, count, date,
       ' <span class="mut small">(ancien prix)</span>' if stale else '')
    for label, price, merchant, count, slug, date, stale in idx)

index_body = """
<p>Les prix des téléphones vendus au Maroc, relevés chez les marchands qui laissent un robot identifié lire leurs fiches, avec la date et l'heure de chaque relevé. Une page par modèle, avec les deux marchands comparés quand le modèle existe chez les deux.</p>

<div class="note"><p><b>%(n)d modèles avec deux prix connus.</b> La colonne « Marchands avec prix du jour » compte les prix relus aujourd’hui. Les anciens prix gardent leur date et sont marqués.</p></div>

<h2>Modèles comparés</h2>
<div style="overflow-x:auto">
<table>
<tr><th>Modèle</th><th>À partir de</th><th>Le moins cher chez</th><th>Marchands avec prix du jour</th><th>Relevé le</th></tr>
%(idx_rows)s
</table>
</div>

<h2>La méthode, en trois lignes</h2>
<ul>
<li><b>Un relevé par jour, daté à l'heure près.</b> Chaque prix porte l'heure de sa lecture, pas celle de la page.</li>
<li><b>Deux marchands, pas trente.</b> Aymen Store et eZone : les seuls, parmi ceux que nous avons vérifiés, qui publient des prix lisibles et dont les conditions autorisent la lecture automatique. Jumia a été retiré : ses conditions interdisent la collecte automatisée sans accord écrit. Electroplanet, Marjane, iStyle et ElectroMall sont écartés, sans contournement.</li>
<li><b>Aucun modèle de remplacement.</b> Si un marchand n'a pas le modèle exact, sa ligne est absente et c'est écrit sur la page du modèle.</li>
</ul>
<h2>Les modèles qu'un seul marchand vend</h2>
<p>Certains modèles ne sont vendus que par un seul des trois marchands. Ils ne figurent pas dans le tableau ci-dessus, parce qu'une page à un seul prix ne compare rien. Ils ont leur propre section, <a href="/prix-un-seul-marchand.html">prix constatés chez un seul marchand</a> : même méthode, même date, même heure de relevé, mais un prix attribué sans comparaison.</p>

<p>La méthode complète est rappelée en bas de chaque page produit. Pour comprendre les frais qui s'ajoutent à un achat en ligne au Maroc, voir la page <a href="/douane-aliexpress-maroc.html">douane</a>.</p>
""" % dict(idx_rows=idx_rows, n=len(idx))

P6.append(dict(slug="comparateur-telephones",
               title="Comparateur de prix téléphones au Maroc : relevés datés",
               desc="Comparateur de prix de smartphones au Maroc : prix relevés chez Aymen Store et eZone, datés à l'heure près, avec la méthode de relevé.",
               h1="Comparateur de prix téléphones au Maroc",
               body=index_body))
