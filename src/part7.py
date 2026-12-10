# -*- coding: utf-8 -*-
"""Prix constates chez un seul marchand: pages separees, sans comparaison."""
import re

P7 = []

SINGLE_METHOD = """
<h2>Comment ce prix a été relevé</h2>
<ol>
<li><b>Un robot identifié, une requête par fiche et par jour.</b> La lecture est faite par un programme qui se présente comme <code>TMBTP-PriceBot/1.0</code>, avec une adresse de contact, une seule requête par fiche produit et par jour, quelle que soit la capacité demandée. Aucune page de recherche n'est ouverte : la fiche produit est lue directement.</li>
<li><b>Le prix lu est celui que le marchand publie.</b> Chez eZone, il vient des données structurées de la fiche (JSON-LD). Aymen Store ne publie pas le prix de chaque capacité en données structurées : le prix est lu dans son tableau « prix par capacité » et dans le prix affiché, qui doivent donner le même montant.</li>
<li><b>La capacité est vérifiée, jamais supposée.</b> Le prix n'est publié que si le nom de la fiche ou son sélecteur de capacité porte bien la capacité annoncée. Un prix unique affiché sans sélecteur n'est jamais attribué à une autre capacité : la page n'existe pas plutôt que d'exister avec un prix approximatif.</li>
<li><b>Liens simples.</b> Aucun lien de cette page n'est affilié : aucun programme n'est encore actif. Si un lien le devient un jour, il sera signalé, et le prix affiché restera celui du marchand, sans commission ajoutée.</li>
</ol>
"""


def storage_of(sku):
    m = re.search(r'-(64|128|256|512)go$', sku)
    if m:
        return int(m.group(1))
    m = re.search(r'-([12])to$', sku)
    if m:
        return int(m.group(1)) * 1024
    return None


def has_sto(txt, st):
    t = re.sub(r'[\s\u00a0]', '', txt or '').lower()
    if not st:
        return False
    if st >= 1024:
        return ('%dto' % (st // 1024)) in t or ('%dtb' % (st // 1024)) in t
    return ('%dgo' % st) in t or ('%dgb' % st) in t


def attributable(sku, o):
    st = storage_of(sku)
    if o.get('variant_label'):
        return has_sto(o['variant_label'], st)
    if has_sto(o['url'].rsplit('/', 2)[-2], st):
        return True
    return has_sto(o.get('name'), st)


singles = []
for d in SKUS:
    ok = [o for o in d['offers'] if o.get('ok') and o.get('price')]
    if len(ok) != 1:
        continue
    o = ok[0]
    if not attributable(d['sku'], o):
        continue
    singles.append((d, o))

singles.sort(key=lambda x: x[1]['price'])


def single_page(d, o):
    date_fr = fr_date(d['collected_at'].split()[0])
    hour_fr = fr_hour(o['read_at'].split()[1])
    merchant = o['merchant']
    others = [m for m in ('Aymen Store', 'eZone') if m != merchant]
    body = """
<p>Le prix du <b>%(label)s</b> chez <b>%(merchant)s</b>, relevé le %(date)s à %(hour)s, heure du Maroc, sur la fiche du marchand.</p>

<div class="note"><p><b>Pas de comparaison sur cette page.</b> Un seul des deux marchands suivis vend ce modèle aujourd'hui : %(others)s ne l'avaient pas au moment du relevé. Il n'y a donc rien à comparer, et aucun autre téléphone n'est mis à la place. Ce prix est daté, attribué et cliquable ; c'est tout ce que cette page affirme.</p></div>

<h2>Le prix relevé le %(date)s</h2>
<div style="overflow-x:auto">
<table>
<tr><th>Marchand</th><th>Prix TTC</th><th>Stock</th><th>Relevé</th><th>Lien</th></tr>
%(row)s
</table>
</div>
<p class="small mut">Prix affiché par le marchand au moment du relevé, en dirhams, TTC. « TTC » veut dire que la TVA marocaine est incluse ; cela ne veut pas dire que la livraison est incluse.</p>

<h2>Ce que ce marchand promet, d'après sa propre page</h2>
<p>Ces lignes reprennent ce que %(merchant)s écrit lui-même sur son site, sans ajout de notre part.</p>
%(promises)s

%(not_included)s
%(method)s

<p class="small mut">Le même relevé sert aux <a href="/comparateur-telephones.html">modèles comparés chez plusieurs marchands</a>. Tous les modèles à un seul marchand sont listés sur <a href="/prix-un-seul-marchand.html">cette page</a>. Une erreur dans un prix ? <a href="/affiliation.html">Écrivez-nous</a> avec le modèle et l'heure du relevé : la ligne est vérifiée et corrigée, ou retirée.</p>
""" % dict(label=d['label'], merchant=merchant, date=date_fr, hour=hour_fr,
           others=' et '.join(others), row=row(o), promises=promise_table([merchant]),
           not_included=NOT_INCLUDED.replace("Ce que ces prix ne comprennent pas", "Ce que ce prix ne comprend pas"), method=SINGLE_METHOD)
    return dict(slug='prix-' + d['sku'],
                title='%s : prix au Maroc chez %s (relevé du %s)' % (d['label'], merchant, date_fr),
                desc="Prix du %s chez %s au Maroc, relevé le %s à %s, heure du Maroc. Un seul marchand vend ce modèle : pas de comparaison, un prix daté et attribué." % (
                    d['label'], merchant, date_fr, hour_fr),
                h1='%s : le prix chez %s' % (d['label'], merchant),
                body=body)


for d, o in singles:
    P7.append(single_page(d, o))

idx_rows = '\n'.join(
    '<tr><td><a href="/prix-%s.html">%s</a></td><td style="white-space:nowrap">%s DH</td><td>%s</td><td style="white-space:nowrap">%s</td></tr>'
    % (d['sku'], d['label'], fr_num(o['price']), o['merchant'], fr_date(d['collected_at'].split()[0]))
    for d, o in singles)

index_body = """
<p>Ces modèles ne sont vendus que par <b>un seul</b> des deux marchands dont nous lisons les prix. Il n'y a donc pas de comparaison possible : chaque page donne un prix daté, attribué à son marchand, avec le lien direct vers sa fiche. Rien d'autre n'y est affirmé.</p>

<div class="note"><p><b>%(n)d modèles, un seul marchand chacun, relevé du %(date)s.</b> Ces pages ne sont pas des comparateurs et ne prétendent pas l'être. Si un deuxième marchand met le modèle en vente, la page bascule dans les <a href="/comparateur-telephones.html">modèles comparés</a> au relevé suivant.</p></div>

<h2>Prix constatés, un marchand par modèle</h2>
<div style="overflow-x:auto">
<table>
<tr><th>Modèle</th><th>Prix relevé</th><th>Marchand</th><th>Relevé le</th></tr>
%(rows)s
</table>
</div>

<h2>Pourquoi ces pages existent</h2>
<p>Quand quelqu'un cherche le prix d'un iPhone 16 au Maroc, la réponse utile est un prix réel, daté, avec la fiche du marchand. Un seul prix attribué répond à cette question ; le transformer en comparaison serait faux. Ces pages gardent donc la même méthode et les mêmes règles que les comparateurs : une requête par fiche et par jour, un robot identifié, aucune capacité supposée, aucun prix inventé, aucun marchand bloquant contourné.</p>
<p>La méthode complète est rappelée en bas de chaque page. Les modèles vendus par au moins deux marchands sont sur le <a href="/comparateur-telephones.html">comparateur</a>.</p>
""" % dict(n=len(singles), date=fr_date(singles[0][0]['collected_at'].split()[0]) if singles else '', rows=idx_rows)

P7.append(dict(slug='prix-un-seul-marchand',
               title='Prix constatés chez un seul marchand : téléphones au Maroc',
               desc="Les téléphones vendus par un seul marchand au Maroc : un prix daté et attribué par modèle, sans comparaison, avec le lien vers la fiche du marchand.",
               h1='Prix constatés chez un seul marchand',
               body=index_body))
