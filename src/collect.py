# -*- coding: utf-8 -*-
"""Collecte les prix d'un produit chez les marchands autorises (robots.txt OK).
Une requete par URL, une fois par jour. Ecrit un instantane JSON date."""
import glob, json, os, re, ssl, sys, time, datetime, zoneinfo, urllib.request, urllib.error, html as H

UA = {'User-Agent': 'TMBTP-PriceBot/1.0 (+https://aliexpress.tmbtpstudio.com/contact.html)'}
CTX = ssl.create_default_context()  # verification TLS active : pas de desactivation, jamais
TZ = zoneinfo.ZoneInfo('Africa/Casablanca')
SNAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prices')

SKUS = {
    'iphone-18-pro-256go': {
        'label': 'iPhone 18 Pro 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-18-pro/', 'rule': 'aymen_variant', 'variant': '256GB'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-18-pro-prix-maroc-ttc-256-go', 'rule': 'jsonld'},
        ],
    },
    'iphone-18-pro-max-256go': {
        'label': 'iPhone 18 Pro Max 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-18-pro-max/', 'rule': 'aymen_variant', 'variant': '256GB'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-18-pro-max-prix-maroc-ttc-256go', 'rule': 'jsonld'},
        ],
    },
    'iphone-17-pro-max-256go': {
        'label': 'iPhone 17 Pro Max 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-17-pro-max/', 'rule': 'aymen_variant', 'variant': '256GB'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-17-pro-max-prix-maroc-ttc-256go', 'rule': 'jsonld'},
        ],
    },
    'iphone-17-pro-256go': {
        'label': 'iPhone 17 Pro 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-17-pro/', 'rule': 'aymen_variant', 'variant': '256GB'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-17-pro-prix-maroc-ttc-256go', 'rule': 'jsonld'},
        ],
    },
    'galaxy-s26-ultra-256go': {
        'label': 'Samsung Galaxy S26 Ultra 256 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-s26-ultra-prix-maroc-ttc-12go-256go', 'rule': 'jsonld'},
        ],
    },
    'galaxy-a57-256go': {
        'label': 'Samsung Galaxy A57 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/samsung-galaxy-a57-8go-256go', 'rule': 'aymen_variant', 'variant': '256GB'},
        ],
    },
    'iphone-17-256go': {
        'label': 'iPhone 17 256 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-17-prix-maroc-ttc-256go', 'rule': 'jsonld'},
        ],
    },
    'iphone-17-pro-512go': {
        'label': 'iPhone 17 Pro 512 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-17-pro/', 'rule': 'aymen_variant', 'variant': '512GB'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-17-pro-prix-maroc-ttc-512go', 'rule': 'jsonld'},
        ],
    },
    'iphone-17-pro-max-512go': {
        'label': 'iPhone 17 Pro Max 512 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-17-pro-max/', 'rule': 'aymen_variant', 'variant': '512GB'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-17-pro-max-prix-maroc-ttc-512go', 'rule': 'jsonld'},
        ],
    },
    'iphone-18-pro-512go': {
        'label': 'iPhone 18 Pro 512 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-18-pro/', 'rule': 'aymen_variant', 'variant': '512GB'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-18-pro-prix-maroc-ttc-512-go', 'rule': 'jsonld'},
        ],
    },
    'iphone-18-pro-max-512go': {
        'label': 'iPhone 18 Pro Max 512 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-18-pro-max/', 'rule': 'aymen_variant', 'variant': '512GB'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-18-pro-max-prix-maroc-ttc-512go', 'rule': 'jsonld'},
        ],
    },
    'galaxy-s26-256go': {
        'label': 'Samsung Galaxy S26 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/samsung-galaxy-s26-256go/', 'rule': 'aymen_variant', 'variant': '256GB'},
        ],
    },
    'galaxy-a57-128go': {
        'label': 'Samsung Galaxy A57 128 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/samsung-galaxy-a57-8go-128go/', 'rule': 'aymen_variant', 'variant': '128GB'},
        ],
    },

    'iphone-16e-128go': {
        'label': 'iPhone 16e 128 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-16e-128-gb/', 'rule': 'jsonld'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/apple-iphone-16e-prix-maroc-128-go', 'rule': 'jsonld'},
        ],
    },
    'iphone-air-256go': {
        'label': 'iPhone Air 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-air/', 'rule': 'jsonld'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-air-prix-maroc-ttc-256go', 'rule': 'jsonld'},
        ],
    },
    'iphone-duo-512go': {
        'label': 'iPhone Duo 512 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-duo-prix-maroc-ttc-512-go', 'rule': 'jsonld'},
        ],
    },
    'iphone-17-pro-1to': {
        'label': 'iPhone 17 Pro 1 To',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-17-pro/', 'rule': 'jsonld'},
        ],
    },
    'iphone-17-pro-max-1to': {
        'label': 'iPhone 17 Pro Max 1 To',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-17-pro-max/', 'rule': 'jsonld'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-17-pro-max-prix-maroc-ttc-1to', 'rule': 'jsonld'},
        ],
    },
    'iphone-18-pro-1to': {
        'label': 'iPhone 18 Pro 1 To',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-18-pro/', 'rule': 'jsonld'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-18-pro-prix-maroc-ttc-1-to', 'rule': 'jsonld'},
        ],
    },
    'iphone-18-pro-max-1to': {
        'label': 'iPhone 18 Pro Max 1 To',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-18-pro-max/', 'rule': 'jsonld'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-18-pro-max-prix-maroc-ttc-1to', 'rule': 'jsonld'},
        ],
    },
    'iphone-12-64go': {
        'label': 'iPhone 12 64 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-12-64go/', 'rule': 'jsonld'},
        ],
    },
    'galaxy-s26-512go': {
        'label': 'Samsung Galaxy S26 512 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/samsung-galaxy-s26-512go/', 'rule': 'jsonld'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-s26-prix-maroc-ttc-12-go-512-go', 'rule': 'jsonld'},
        ],
    },
    'galaxy-s26-ultra-512go': {
        'label': 'Samsung Galaxy S26 Ultra 512 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/samsung-galaxy-s26-ultra/', 'rule': 'jsonld'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-s26-ultra-prix-maroc-ttc-12go-512go', 'rule': 'jsonld'},
        ],
    },
    'galaxy-s26-fe-256go': {
        'label': 'Samsung Galaxy S26 FE 256 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-s26-fe-prix-maroc-8-go-256-go', 'rule': 'jsonld'},
        ],
    },
    'galaxy-a07-64go': {
        'label': 'Samsung Galaxy A07 64 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-a07-prix-maroc-ttc-4-go-64-go', 'rule': 'jsonld'},
        ],
    },
    'galaxy-a07-128go': {
        'label': 'Samsung Galaxy A07 128 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-a07-prix-maroc-ttc-4-go-128-go', 'rule': 'jsonld'},
        ],
    },

    'iphone-16-128go': {
        'label': 'iPhone 16 128 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/apple-iphone-16-prix-maroc-128-go', 'rule': 'jsonld'},
        ],
    },
    'iphone-16-plus-128go': {
        'label': 'iPhone 16 Plus 128 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/apple-iphone-16-plus-prix-maroc-128-go', 'rule': 'jsonld'},
        ],
    },
    'iphone-16-256go': {
        'label': 'iPhone 16 256 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/apple-iphone-16-prix-maroc-256-go', 'rule': 'jsonld'},
        ],
    },
    'iphone-16-plus-256go': {
        'label': 'iPhone 16 Plus 256 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/apple-iphone-16-plus-prix-maroc-256-go', 'rule': 'jsonld'},
        ],
    },
    'iphone-16-512go': {
        'label': 'iPhone 16 512 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/apple-iphone-16-prix-maroc-512-go', 'rule': 'jsonld'},
        ],
    },
    'iphone-16-plus-512go': {
        'label': 'iPhone 16 Plus 512 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/apple-iphone-16-plus-prix-maroc-512-go', 'rule': 'jsonld'},
        ],
    },
    'iphone-16e-256go': {
        'label': 'iPhone 16e 256 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/apple-iphone-16e-prix-maroc-256-go', 'rule': 'jsonld'},
        ],
    },
    'iphone-17e-256go': {
        'label': 'iPhone 17e 256 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-17e-prix-maroc-ttc-256go', 'rule': 'jsonld'},
        ],
    },
    'iphone-16e-512go': {
        'label': 'iPhone 16e 512 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/apple-iphone-16e-prix-maroc-512-go', 'rule': 'jsonld'},
        ],
    },
    'iphone-17e-512go': {
        'label': 'iPhone 17e 512 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-17e-prix-maroc-ttc-512go', 'rule': 'jsonld'},
        ],
    },
    'iphone-air-512go': {
        'label': 'iPhone Air 512 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-air-prix-maroc-ttc-512go', 'rule': 'jsonld'},
        ],
    },
    'iphone-air-1to': {
        'label': 'iPhone Air 1 To',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-air-prix-maroc-ttc-1to', 'rule': 'jsonld'},
        ],
    },
    'iphone-17-512go': {
        'label': 'iPhone 17 512 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-17-prix-maroc-ttc-512go', 'rule': 'jsonld'},
        ],
    },
    'iphone-duo-256go': {
        'label': 'iPhone Duo 256 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-duo-prix-maroc-ttc-256-go', 'rule': 'jsonld'},
        ],
    },
    'iphone-18-pro-2to': {
        'label': 'iPhone 18 Pro 2 To',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-18-pro-prix-maroc-ttc-2-to', 'rule': 'jsonld'},
        ],
    },
    'iphone-18-pro-max-2to': {
        'label': 'iPhone 18 Pro Max 2 To',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-18-pro-max-prix-maroc-ttc-2to', 'rule': 'jsonld'},
        ],
    },
    'galaxy-s26-plus-256go': {
        'label': 'Samsung Galaxy S26 Plus 256 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-s26-plus-prix-maroc-ttc-12go-256go', 'rule': 'jsonld'},
        ],
    },
    'galaxy-s26-plus-512go': {
        'label': 'Samsung Galaxy S26 Plus 512 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-s26-plus-prix-maroc-ttc-12go-512go', 'rule': 'jsonld'},
        ],
    },
    'galaxy-s26-ultra-1to': {
        'label': 'Samsung Galaxy S26 Ultra 1 To',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-s26-ultra-prix-maroc-ttc-16go-1to', 'rule': 'jsonld'},
        ],
    },
    'galaxy-a17-128go': {
        'label': 'Samsung Galaxy A17 128 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-a17-prix-maroc-4-go-128-go', 'rule': 'jsonld'},
        ],
    },
    'galaxy-a17-256go': {
        'label': 'Samsung Galaxy A17 256 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-a17-prix-maroc-8-go-256-go', 'rule': 'jsonld'},
        ],
    },
    'galaxy-a27-128go': {
        'label': 'Samsung Galaxy A27 128 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-a27-5g-prix-maroc-6-go-128-go', 'rule': 'jsonld'},
        ],
    },
    'galaxy-a27-256go': {
        'label': 'Samsung Galaxy A27 256 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-a27-5g-prix-maroc-8-go-256-go', 'rule': 'jsonld'},
        ],
    },
    'galaxy-s25-ultra-256go': {
        'label': 'Samsung Galaxy S25 Ultra 256 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-s25-ultra-prix-maroc-12-go-256-go', 'rule': 'jsonld'},
        ],
    },
    'galaxy-s25-ultra-512go': {
        'label': 'Samsung Galaxy S25 Ultra 512 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-s25-ultra-prix-maroc-12-go-512-go', 'rule': 'jsonld'},
        ],
    },
    'galaxy-s25-ultra-1to': {
        'label': 'Samsung Galaxy S25 Ultra 1 To',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-s25-ultra-prix-maroc-12-go-1-to', 'rule': 'jsonld'},
        ],
    },
    'galaxy-s25-fe-256go': {
        'label': 'Samsung Galaxy S25 FE 256 Go',
        'offers': [
        ],
    },
    'pixel-11-pro-256go': {
        'label': 'Google Pixel 11 Pro 256 Go',
        'offers': [
        ],
    },
    'galaxy-a37-256go': {
        'label': 'Samsung Galaxy A37 256 Go',
        'offers': [
        ],
    },
    'pixel-10a-128go': {
        'label': 'Google Pixel 10a 128 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/google-pixel-10a-128go/', 'rule': 'jsonld'},
        ],
    },

    'pixel-10a-256go': {
        'label': 'Google Pixel 10a 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/google-pixel-10a-256go/', 'rule': 'jsonld'},
        ],
    },
    'pixel-11-256go': {
        'label': 'Google Pixel 11 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/google-pixel-11-256go/', 'rule': 'jsonld'},
        ],
    },
    'galaxy-z-flip-8-256go': {
        'label': 'Samsung Galaxy Z Flip 8 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/samsung-galaxy-z-flip-8-256go/', 'rule': 'jsonld'},
        ],
    },
    'galaxy-a37-128go': {
        'label': 'Samsung Galaxy A37 128 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/samsung-galaxy-a37-6go-128go/', 'rule': 'jsonld'},
        ],
    },
    'iphone-13-128go': {
        'label': 'iPhone 13 128 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-13-128go/', 'rule': 'jsonld'},
        ],
    },
    'iphone-13-256go': {
        'label': 'iPhone 13 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-13-256go/', 'rule': 'jsonld'},
        ],
    },
    'iphone-13-pro-256go': {
        'label': 'iPhone 13 Pro 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-13-pro-256go/', 'rule': 'jsonld'},
        ],
    },
    'iphone-13-pro-max-256go': {
        'label': 'iPhone 13 Pro Max 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-13-pro-max-256go/', 'rule': 'jsonld'},
        ],
    },
    'iphone-12-128go': {
        'label': 'iPhone 12 128 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-12-128go/', 'rule': 'jsonld'},
        ],
    },
    'iphone-12-pro-256go': {
        'label': 'iPhone 12 Pro 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-12-pro-256go/', 'rule': 'jsonld'},
        ],
    },
    'iphone-xr-64go': {
        'label': 'iPhone XR 64 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-xr-64go/', 'rule': 'jsonld'},
        ],
    },
}

# Jumia retire le 10 decembre 2026. Ses conditions d'utilisation
# (pay.jumia.ma/cms/customers-terms-and-conditions.html) interdisent "des activites de collecte de
# donnees systematiques ou automatisees (y compris ... le grattage, l'exploration de donnees,
# l'extraction de donnees et la collecte de donnees)" sans accord ecrit expres, et interdisent
# d'acceder au site "a l'aide de tout robot, araignee ou tout autre moyen automatise, sauf a des fins
# d'indexation des moteurs de recherche". Le robots.txt ne donne pas ce consentement.
EXCLUDED_MERCHANTS = ('Jumia',)
SKUS = {k: dict(v, offers=[o for o in v['offers'] if o['merchant'] not in EXCLUDED_MERCHANTS])
        for k, v in SKUS.items()}
SKUS = {k: v for k, v in SKUS.items() if v['offers']}

SKUS.update({
    'pixel-10-pro-128go': {
        'label': 'Google Pixel 10 Pro 128 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/google-pixel-10-pro-128go/', 'rule': 'jsonld'},
        ],
    },
    'pixel-10-pro-256go': {
        'label': 'Google Pixel 10 Pro 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/google-pixel-10-pro-256go/', 'rule': 'jsonld'},
        ],
    },
    'pixel-10-pro-xl-256go': {
        'label': 'Google Pixel 10 Pro XL 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/google-pixel-10-pro-xl-256go/', 'rule': 'jsonld'},
        ],
    },
})


class TLSError(Exception):
    pass


_CACHE = {}


REQUEST_TIMEOUT_SECONDS = 40.0
MERCHANT_BUDGET_SECONDS = 300.0


def fetch(url, timeout=REQUEST_TIMEOUT_SECONDS):
    if url in _CACHE:
        return _CACHE[url]
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=max(0.1, timeout), context=CTX)
    except ssl.SSLCertVerificationError as e:
        raise TLSError('certificat TLS non verifiable: %s' % e.verify_message)
    except urllib.error.URLError as e:
        if isinstance(getattr(e, 'reason', None), ssl.SSLCertVerificationError):
            raise TLSError('certificat TLS non verifiable: %s' % e.reason.verify_message)
        raise
    try:
        out = (r.status, r.read().decode('utf-8', 'replace'))
    finally:
        r.close()
    _CACHE[url] = out
    return out



def ld_nodes(html):
    out = []
    for b in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        try:
            d = json.loads(b)
        except Exception:
            continue
        stack = [d]
        while stack:
            n = stack.pop()
            if isinstance(n, dict):
                out.append(n)
                stack.extend(n.values())
            elif isinstance(n, list):
                stack.extend(n)
    return out


def clean_price(txt):
    t = re.sub(r'[\s\u00a0\u202f]', '', txt or '')
    m = re.search(r'(\d[\d.,]*)', t)
    if not m:
        return None
    s = m.group(1).rstrip('.,')
    if ',' in s and '.' in s:      # 19,499.00 -> 19499.00
        s = s.replace(',', '')
    elif ',' in s:
        head, _, tail = s.rpartition(',')
        s = s.replace(',', '') if len(tail) == 3 else head + '.' + tail
    return float(s)


def parse_jsonld(html):
    prod = None
    for n in ld_nodes(html):
        if n.get('@type') == 'Product' and n.get('offers'):
            prod = n
            break
    if not prod:
        return {}
    off = prod['offers']
    if isinstance(off, list):
        off = off[0]
    res = {'name': prod.get('name'), 'price': None, 'currency': off.get('priceCurrency'),
           'stock': None, 'seller': (off.get('seller') or {}).get('name') if isinstance(off.get('seller'), dict) else None}
    if off.get('@type') == 'AggregateOffer':
        res['price'] = off.get('lowPrice')
        res['price_note'] = 'fourchette %s-%s' % (off.get('lowPrice'), off.get('highPrice'))
    else:
        res['price'] = float(off['price']) if off.get('price') is not None else None
    av = (off.get('availability') or '')
    res['stock'] = 'En stock' if 'InStock' in av else ('Rupture' if 'OutOfStock' in av else av or None)
    # prix barre si present
    for sp in (off.get('priceSpecification') or []):
        if isinstance(sp, dict) and 'Strikethrough' in str(sp.get('priceType', '')):
            res['price_before'] = float(sp['price'])
    return res


def parse_aymen_variant(html, variant):
    res = {}
    # ligne "256 Go ... 16 000 MAD"
    m = re.search(r'data-opt="Stockage" data-val="%s"[^>]*>\s*<span>([^<]+)</span>\s*<b>([^<]+)</b>' % re.escape(variant), html)
    if m:
        res['variant_label'] = H.unescape(m.group(1)).strip()
        res['price'] = clean_price(H.unescape(m.group(2)))
        res['currency'] = 'MAD'
    # prix affiche principal
    mp = re.search(r'data-pprice>([^<]+)<small>([^<]+)</small>', html)
    if mp:
        res['price_displayed'] = clean_price(mp.group(1))
    ms = re.search(r'class="stock-dot[^"]*"[^>]*>([^<]+)<', html)
    if ms:
        res['stock'] = H.unescape(ms.group(1)).strip()
    if not res.get('price'):
        mp2 = re.search(r'data-pprice>([^<]+)<small>([^<]+)</small>', html)
        if mp2:
            res['price'] = clean_price(mp2.group(1))
            res['variant_note'] = 'prix unique, pas de selecteur de capacite'
    mh = re.search(r'<h1>([^<]+)</h1>', html)
    if mh:
        res['name'] = H.unescape(mh.group(1)).strip()
    # recoupement JSON-LD
    ld = parse_jsonld(html)
    if ld.get('price_note'):
        res['ld_aggregate'] = ld.get('price_note')
    return res


def load_previous_snapshot(sku_key):
    path = os.path.join(SNAP, sku_key + '.json')
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def keep_last_known(rec, previous, reason, budget_skipped=False):
    now = datetime.datetime.now(TZ).strftime('%Y-%m-%d %H:%M')
    if previous and previous.get('ok') and previous.get('price') is not None:
        kept = dict(previous)
        kept.update({'ok': True, 'stale': True, 'stale_since': previous.get('stale_since') or now,
                     'stale_reason': reason, 'last_error': rec.get('error'),
                     'budget_skipped': bool(budget_skipped)})
        if budget_skipped:
            kept['last_skipped_at'] = now
        else:
            kept['last_attempt_at'] = now
        return kept
    rec['ok'] = False
    rec['stale'] = False
    rec['budget_skipped'] = bool(budget_skipped)
    rec['stale_reason'] = reason
    if budget_skipped:
        rec['last_skipped_at'] = now
    elif not rec.get('read_at'):
        rec['read_at'] = now
    return rec



def collect(sku_key, merchant_stats, previous_snapshot):
    sku = SKUS[sku_key]
    out = {'sku': sku_key, 'label': sku['label'], 'offers': []}
    previous_offers = {
        (o.get('merchant'), o.get('url')): o
        for o in (previous_snapshot or {}).get('offers', [])
    }
    for o in sku['offers']:
        merchant = o['merchant']
        stats = merchant_stats[merchant]
        stats['seen_skus'].add(sku_key)
        rec = {'merchant': merchant, 'url': o['url']}
        old = previous_offers.get((merchant, o['url']))
        if stats['started_at'] is None:
            stats['started_at'] = time.monotonic()
        elapsed = time.monotonic() - stats['started_at']
        remaining = MERCHANT_BUDGET_SECONDS - elapsed
        if stats['budget_hit'] or remaining <= 0:
            if not stats['budget_hit']:
                stats['budget_hit'] = True
                stats['finished_at'] = time.monotonic()
            stats['skipped_skus'].add(sku_key)
            rec = keep_last_known(rec, old, 'budget marchand épuisé', budget_skipped=True)
            out['offers'].append(rec)
            continue

        stats['attempted_skus'].add(sku_key)
        stats['requests'] += 1
        try:
            st, html = fetch(o['url'], timeout=min(REQUEST_TIMEOUT_SECONDS, remaining))
            rec['http'] = st
            if o['rule'] == 'jsonld':
                rec.update(parse_jsonld(html))
            else:
                rec.update(parse_aymen_variant(html, o['variant']))
            rec['read_at'] = datetime.datetime.now(TZ).strftime('%Y-%m-%d %H:%M')
            rec['ok'] = rec.get('price') is not None
            if rec['ok']:
                rec['stale'] = False
                rec['budget_skipped'] = False
            else:
                rec['error'] = 'prix non trouvé dans la fiche'
        except TLSError as e:
            rec['ok'] = False
            rec['dropped'] = 'tls'
            rec['error'] = str(e)[:200]
            rec['read_at'] = datetime.datetime.now(TZ).strftime('%Y-%m-%d %H:%M')
        except Exception as e:
            rec['ok'] = False
            rec['error'] = str(e)[:200]
            rec['read_at'] = datetime.datetime.now(TZ).strftime('%Y-%m-%d %H:%M')

        if not rec.get('ok'):
            stats['failed_skus'].add(sku_key)
            rec = keep_last_known(rec, old, rec.get('error') or 'lecture échouée')
        out['offers'].append(rec)

        elapsed = time.monotonic() - stats['started_at']
        remaining = MERCHANT_BUDGET_SECONDS - elapsed
        if remaining > 0:
            time.sleep(min(2, remaining))
            stats['finished_at'] = time.monotonic()
        elif len(stats['attempted_skus']) < len(stats['expected_skus']):
            stats['budget_hit'] = True
            stats['finished_at'] = time.monotonic()
        else:
            stats['finished_at'] = time.monotonic()

    out['collected_at'] = datetime.datetime.now(TZ).strftime('%Y-%m-%d %H:%M')
    out['collected_date'] = datetime.datetime.now(TZ).strftime('%Y-%m-%d')
    return out


def already_collected_today(key):
    prev = load_previous_snapshot(key)
    today = datetime.datetime.now(TZ).strftime('%Y-%m-%d')
    return prev if prev and prev.get('collected_date') == today else None


def was_skipped_yesterday(merchant, today):
    yesterday = (datetime.date.fromisoformat(today) - datetime.timedelta(days=1)).isoformat()
    for path in glob.glob(os.path.join(SNAP, '*.json')):
        try:
            with open(path, encoding='utf-8') as f:
                data = json.load(f)
        except (OSError, ValueError):
            continue
        if data.get('collected_date') == yesterday and any(
                o.get('merchant') == merchant and o.get('budget_skipped') for o in data.get('offers', [])):
            return True
    return False


def build_merchant_stats(keys=None):
    expected = {}
    selected = set(keys) if keys is not None else set(SKUS)
    for key, sku in SKUS.items():
        if key not in selected:
            continue
        for offer in sku['offers']:
            expected.setdefault(offer['merchant'], set()).add(key)
    return {merchant: {'expected_skus': skus, 'seen_skus': set(), 'attempted_skus': set(),
                       'skipped_skus': set(), 'failed_skus': set(), 'requests': 0,
                       'started_at': None, 'finished_at': None, 'budget_hit': False}
            for merchant, skus in expected.items()}


def print_merchant_summary(stats, today):
    for merchant, item in sorted(stats.items()):
        finish = item['finished_at']
        elapsed = max(0.0, finish - item['started_at']) if finish is not None and item['started_at'] is not None else 0.0
        attempted, total, skipped = len(item['attempted_skus']), len(item['expected_skus']), len(item['skipped_skus'])
        status = 'oui (%d restant(s))' % skipped if skipped else 'non'
        line = 'MARCHAND %s: %d/%d SKU tentés, %.1fs, ignoré=%s, échecs=%d' % (
            merchant, attempted, total, elapsed, status, len(item['failed_skus']))
        if skipped and was_skipped_yesterday(merchant, today):
            line += ' - IGNORÉ DEUX JOURS DE SUITE'
        print(line)








if __name__ == '__main__':
    os.makedirs(SNAP, exist_ok=True)
    # Preflight reseau : un essai court par marchand avant la collecte. Sans lui, des
    # delais depasses consomment le budget des marchands et le job echoue en disant
    # seulement « aucun prix releve », sans nommer la cause.
    if '--no-preflight' not in sys.argv:
        import preflight
        rc = preflight.main()
        if rc != 0:
            sys.exit(rc)
    force = '--force' in sys.argv
    keys = [a for a in sys.argv[1:] if not a.startswith('--')] or list(SKUS)
    merchant_stats = build_merchant_stats(keys)
    for k in keys:
        prev = load_previous_snapshot(k)
        today = datetime.datetime.now(TZ).strftime('%Y-%m-%d')
        today_snapshot = already_collected_today(k)
        if today_snapshot and not force:
            print('SKIP %s: already recorded today (%s); use --force only for an intentional repeat.' %
                  (k, today_snapshot.get('collected_at')))
            continue
        if today_snapshot and force:
            print('FORCE %s: explicitly repeating the reading made at %s.' % (k, today_snapshot.get('collected_at')))
        data = collect(k, merchant_stats, prev)
        with open(os.path.join(SNAP, k + '.json'), 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        hist = os.path.join(SNAP, 'history', k)
        os.makedirs(hist, exist_ok=True)
        with open(os.path.join(hist, data['collected_date'] + '.json'), 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    print_merchant_summary(merchant_stats, datetime.datetime.now(TZ).strftime('%Y-%m-%d'))
