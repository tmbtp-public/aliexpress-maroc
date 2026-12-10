# -*- coding: utf-8 -*-
"""Verifications du workflow GitHub Actions (aucune dependance hors stdlib).

  python3 ci_check.py fresh <dossier prices>   -> au moins un instantane date d'aujourd'hui
  python3 ci_check.py live  <YYYY-MM-DD>       -> le site publie bien un instantane de cette date
"""
import datetime, glob, json, os, sys, urllib.request, zoneinfo

TZ = zoneinfo.ZoneInfo('Africa/Casablanca')
BASE = 'http://aliexpress.tmbtpstudio.com'
UA = {'User-Agent': 'TMBTP-PriceBot/1.0 (+https://aliexpress.tmbtpstudio.com/contact.html)'}


def fresh(folder):
    today = datetime.datetime.now(TZ).strftime('%Y-%m-%d')
    snaps = []
    for f in sorted(glob.glob(os.path.join(folder, '*.json'))):
        try:
            d = json.load(open(f, encoding='utf-8'))
        except Exception as e:
            print('illisible', f, e)
            continue
        snaps.append((d.get('label'), d.get('collected_date'), [o.get('merchant') for o in d.get('offers', []) if o.get('ok')]))
    for label, date, merchants in snaps:
        print('%-32s %s  %s' % (label, date, ', '.join(merchants)))
    todays = [s for s in snaps if s[1] == today]
    print('instantanes du jour (%s) : %d / %d' % (today, len(todays), len(snaps)))
    if not todays:
        print('ECHEC: aucun instantane date d aujourd hui')
        return 1
    if not any(s[2] for s in todays):
        print('ECHEC: aucun prix lu aujourd hui')
        return 1
    return 0


def live(day):
    url = BASE + '/prices/iphone-18-pro-256go.json'
    try:
        d = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode('utf-8'))
    except Exception as e:
        print('ECHEC: %s injoignable (%s)' % (url, e))
        return 1
    print('%s -> collected_date=%s' % (url, d.get('collected_date')))
    if d.get('collected_date') != day:
        print('ECHEC: le site publie encore le releve du %s (attendu %s)' % (d.get('collected_date'), day))
        return 1
    page = BASE + '/comparateur-telephones.html'
    try:
        html = urllib.request.urlopen(urllib.request.Request(page, headers=UA), timeout=30).read().decode('utf-8', 'replace')
    except Exception as e:
        print('ECHEC: %s injoignable (%s)' % (page, e))
        return 1
    print('%s -> %d octets' % (page, len(html)))
    return 0


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(fresh(sys.argv[2]) if sys.argv[1] == 'fresh' else live(sys.argv[2]))
