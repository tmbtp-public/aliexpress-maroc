# -*- coding: utf-8 -*-
"""Preflight reseau : ce runner peut-il joindre les marchands ?

Un délai dépassé sur chaque fiche coûte ~2 minutes et épuise le budget d'un marchand
en trois essais, ce qui produit un échec « aucun prix relevé » sans dire pourquoi.
Ce contrôle fait un seul essai court par marchand et échoue tout de suite, avec la
cause, si aucun marchand n'est joignable depuis ce runner.
"""
import ssl, sys, time, urllib.request, urllib.error

from collect import SKUS, UA

CTX = ssl.create_default_context()
TIMEOUT = 10


def first_urls():
    seen = {}
    for sku in SKUS.values():
        for o in sku['offers']:
            seen.setdefault(o['merchant'], o['url'])
    return seen


def main():
    urls = first_urls()
    results = []
    for merchant, url in urls.items():
        start = time.monotonic()
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA),
                                       timeout=TIMEOUT, context=CTX)
            try:
                size = len(r.read(2048))
                code = r.status
            finally:
                r.close()
            results.append((merchant, True, code, size, time.monotonic() - start, ''))
        except Exception as e:
            results.append((merchant, False, None, 0, time.monotonic() - start, str(e)[:120]))

    ok = 0
    for merchant, good, code, size, secs, err in results:
        if good:
            ok += 1
            print('OK    %-14s %s  http=%s  %.1fs' % (merchant, 'fiche joignable', code, secs))
        else:
            print('ECHEC %-14s injoignable en %.1fs : %s' % (merchant, secs, err))
    print('marchands joignables : %d/%d' % (ok, len(results)))
    if ok == 0:
        print('ECHEC: aucun marchand joignable depuis ce runner. Le relevé est annulé '
              'avant de consommer le budget. Cause probable : sortie réseau du runner '
              'filtrée, ou marchands indisponibles. Aucun prix ne sera publié aujourd’hui.')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
