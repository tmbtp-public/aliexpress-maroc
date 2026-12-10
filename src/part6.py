# -*- coding: utf-8 -*-
"""Pages comparateur telephones, generees depuis les instantanes de /tmp/site/prices."""
import glob, json, os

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
    return ('<tr><td><b>%s</b>%s</td><td style="white-space:nowrap"><b>%s DH</b>%s</td><td>%s</td>'
            '<td style="white-space:nowrap">%s</td>'
            '<td style="white-space:nowrap"><a href="%s" rel="nofollow noopener">Voir la fiche</a></td></tr>'
            % (o['merchant'], extra, fr_num(o['price']), before, stock,
               fr_hour(o['read_at'].split()[1]), o['url']))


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
    offers = sorted([o for o in d['offers'] if o.get('ok')], key=lambda o: o['price'])
    if len(offers) < 2:
        return None
    collected = d['collected_at'].split()
    date_fr = fr_date(collected[0])
    hours = sorted(set(o['read_at'].split()[1] for o in offers))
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
    rows = '\n'.join(row(o) for o in offers)

    if missing:
        absent = ('<p>%s ne figure pas dans le tableau : ce marchand n\'avait pas ce modèle exact au moment du relevé. '
                  'Aucun autre téléphone n\'est mis à sa place.</p>' % ' et '.join(missing))
    else:
        absent = '<p>Les deux marchands avaient le modèle exact en stock au moment du relevé.</p>'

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

    body = """
<p>Le même téléphone, le même jour, chez les marchands marocains qui publient leur prix en ligne. Chaque ligne porte l'heure exacte à laquelle le prix a été lu, et le lien mène directement à la fiche du marchand. Aucun prix de cette page n'est estimé, converti ou repris d'un autre site.</p>

<div class="note"><p><b>Prix relevés le %(date_fr)s à %(hour_fr)s, heure du Maroc.</b> %(absent_short)s</p></div>

<h2>Les prix du %(date_fr)s</h2>
<div style="overflow-x:auto">
<table>
<tr><th>Marchand</th><th>Prix TTC</th><th>Stock</th><th>Relevé</th><th>Lien</th></tr>
%(rows)s
</table>
</div>
<p class="small mut">Prix affichés par le marchand au moment du relevé, en dirhams, TTC. « TTC » veut dire que la TVA marocaine est incluse, comme sur toutes les boutiques en ligne du pays ; cela ne veut pas dire que la livraison est incluse.</p>
%(absent)s

<h2>L'écart entre le moins cher et le plus cher</h2>
<p>Le prix le plus bas relevé est de <b>%(cheap_price)s DH</b> chez <b>%(cheap_m)s</b>. Le plus haut est de <b>%(dear_price)s DH</b> chez <b>%(dear_m)s</b>. L'écart est de <b>%(spread)s DH</b>, soit <b>%(pct_fr)s %%</b> du prix le plus bas, pour un téléphone identique : même modèle, même capacité, neuf.</p>
<p>%(mid)s</p>
%(flag)s
%(tls_note)s
%(promises)s
%(not_included)s
%(method)s

<h2>Pourquoi seulement ces marchands</h2>
<p>Un comparateur ne vaut que si les prix sont lisibles de façon automatique et si la boutique laisse un robot identifié lire ses fiches. Au Maroc, cette combinaison est rare : les grandes enseignes électroniques soit interdisent la lecture, soit la bloquent techniquement, et la plupart des petites boutiques ne publient pas de données de prix structurées. Les marchands de cette page sont ceux qui remplissent les deux conditions aujourd'hui. La liste est révisée à chaque cycle : une boutique qui bloque est retirée le jour même.</p>

<p class="small mut">Une erreur dans un prix ? <a href="/affiliation.html">Écrivez-nous</a> avec le modèle et l'heure du relevé : la ligne est vérifiée et corrigée, ou retirée. Retour à la <a href="/comparateur-telephones.html">liste des modèles comparés</a>.</p>
""" % dict(date_fr=date_fr, hour_fr=hour_fr, rows=rows,
           absent_short=('Les deux marchands avaient le modèle exact en stock.' if not missing else
                         'Marchand(s) absent(s) du tableau : %s.' % ', '.join(missing)),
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
    offers = sorted([o for o in d['offers'] if o.get('ok')], key=lambda o: o['price'])
    if len(offers) < 2:
        continue
    slug = 'comparateur-' + d['sku']
    idx.append((d['label'], offers[0]['price'], offers[0]['merchant'], len(offers), slug,
                fr_date(d['collected_at'].split()[0])))
idx.sort(key=lambda x: x[1])

idx_rows = '\n'.join(
    '<tr><td><a href="/%s.html">%s</a></td><td style="white-space:nowrap">%s DH</td><td>%s</td><td>%d</td><td style="white-space:nowrap">%s</td></tr>'
    % (s, lab, fr_num(p), m, n, dt) for (lab, p, m, n, s, dt) in idx)

index_body = """
<p>Les prix des téléphones vendus au Maroc, relevés chez les marchands qui laissent un robot identifié lire leurs fiches, avec la date et l'heure de chaque relevé. Une page par modèle, avec les deux marchands comparés quand le modèle existe chez les deux.</p>

<div class="note"><p><b>%(n)d modèles ouverts, un relevé par jour.</b> Chaque page est générée à partir du relevé du jour : le prix, l'heure et le lien viennent de la fiche du marchand, pas d'une saisie à la main. Un modèle dont le relevé échoue est retiré plutôt que laissé en ligne avec un prix périmé.</p></div>

<h2>Modèles comparés</h2>
<div style="overflow-x:auto">
<table>
<tr><th>Modèle</th><th>À partir de</th><th>Le moins cher chez</th><th>Marchands</th><th>Relevé le</th></tr>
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
