# -*- coding: utf-8 -*-
"""Checks actual offer dates locally and confirms a current date reached the public index."""
import datetime, glob, json, os, sys, urllib.request, zoneinfo

TZ = zoneinfo.ZoneInfo('Africa/Casablanca')
BASE = 'http://aliexpress.tmbtpstudio.com'
UA = {'User-Agent': 'TMBTP-PriceBot/1.0 (+https://aliexpress.tmbtpstudio.com/contact.html)'}


def fresh(folder):
    today = datetime.datetime.now(TZ).strftime('%Y-%m-%d')
    fresh_rows = 0
    for path in sorted(glob.glob(os.path.join(folder, '*.json'))):
        try:
            with open(path, encoding='utf-8') as f:
                data = json.load(f)
        except Exception as e:
            print('illisible', path, e)
            continue
        offers = [o for o in data.get('offers', []) if o.get('ok') and o.get('price') is not None
                  and not o.get('stale') and (o.get('read_at') or '').split()[:1] == [today]]
        fresh_rows += len(offers)
        print('%-32s snapshot=%s  prix du jour=%d' %
              (data.get('label', ''), data.get('collected_date'), len(offers)))
    print('prix effectivement relevés aujourd’hui (%s) : %d' % (today, fresh_rows))
    if fresh_rows == 0:
        print('ECHEC: aucun prix effectivement relevé aujourd’hui')
        # Nommer la cause : sans cela le journal dit « zéro prix » et rien de plus.
        reasons = {}
        for path in sorted(glob.glob(os.path.join(folder, '*.json'))):
            try:
                with open(path, encoding='utf-8') as f:
                    data = json.load(f)
            except Exception:
                continue
            for o in data.get('offers', []):
                if o.get('ok'):
                    continue
                reason = (o.get('error') or 'lecture échouée').strip()
                reasons[reason] = reasons.get(reason, 0) + 1
        for reason, count in sorted(reasons.items(), key=lambda kv: -kv[1])[:5]:
            print('  cause (%d fiches) : %s' % (count, reason[:180]))
        if not reasons:
            print('  cause : aucun instantané écrit — la collecte n’a pas démarré')
        return 1
    return 0



def live(day):
    page = BASE + '/comparateur-telephones.html'
    try:
        html = urllib.request.urlopen(urllib.request.Request(page, headers=UA), timeout=30).read().decode('utf-8', 'replace')
    except Exception as e:
        print('ECHEC: %s injoignable (%s)' % (page, e))
        return 1
    print('%s -> %d octets' % (page, len(html)))
    d = datetime.date.fromisoformat(day)
    month_names = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août',
                   'septembre', 'octobre', 'novembre', 'décembre']
    label = '%d %s %d' % (d.day, month_names[d.month - 1], d.year)
    row_count = html.count(label)
    if row_count == 0:
        print('ECHEC: aucune ligne de prix du jour (%s) visible sur l’index' % label)
        return 1
    print('lignes de l’index datées du jour: %d (%s)' % (row_count, label))
    return 0



if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(fresh(sys.argv[2]) if sys.argv[1] == 'fresh' else live(sys.argv[2]))
