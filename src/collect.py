# -*- coding: utf-8 -*-
"""Collecte les prix d'un produit chez les marchands autorises (robots.txt OK).
Une requete par URL, une fois par jour. Ecrit un instantane JSON date."""
import json, os, re, ssl, sys, time, datetime, zoneinfo, urllib.request, urllib.error, html as H

UA = {'User-Agent': 'TMBTP-PriceBot/1.0 (+https://aliexpress.tmbtpstudio.com/contact.html)'}
CTX = ssl.create_default_context()  # verification TLS active : pas de desactivation, jamais
TZ = zoneinfo.ZoneInfo('Africa/Casablanca')
SNAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prices')

SKUS = {
    'iphone-18-pro-256go': {
        'label': 'iPhone 18 Pro 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-18-pro/', 'rule': 'aymen_variant', 'variant': '256GB'},
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/apple-iphone-18-pro-256-go-63-12-go-ram-puce-a20-pro-noir-ios-68489653.html', 'rule': 'jsonld'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-18-pro-prix-maroc-ttc-256-go', 'rule': 'jsonld'},
        ],
    },
    'iphone-18-pro-max-256go': {
        'label': 'iPhone 18 Pro Max 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-18-pro-max/', 'rule': 'aymen_variant', 'variant': '256GB'},
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/apple-iphone-18-pro-max-256gb-noir-black-neuf-68308530.html', 'rule': 'jsonld'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-18-pro-max-prix-maroc-ttc-256go', 'rule': 'jsonld'},
        ],
    },
    'iphone-17-pro-max-256go': {
        'label': 'iPhone 17 Pro Max 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-17-pro-max/', 'rule': 'aymen_variant', 'variant': '256GB'},
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/apple-iphone-17-pro-max-256gb-bleu-intense-smartphone-5g-lte-ip68-dual-sim-a19-pro-hexa-core-ecran-super-retina-xdr-oled-6.9-inch-1320-x-2868-nfcbluetooth-6-ios-26-neuf-67400696.html', 'rule': 'jsonld'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-17-pro-max-prix-maroc-ttc-256go', 'rule': 'jsonld'},
        ],
    },
    'iphone-17-pro-256go': {
        'label': 'iPhone 17 Pro 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-17-pro/', 'rule': 'aymen_variant', 'variant': '256GB'},
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/apple-iphone-17-pro-256gb-silver-67917496.html', 'rule': 'jsonld'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-17-pro-prix-maroc-ttc-256go', 'rule': 'jsonld'},
        ],
    },
    'galaxy-s26-ultra-256go': {
        'label': 'Samsung Galaxy S26 Ultra 256 Go',
        'offers': [
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/samsung-smartphone-galaxy-s26-ultra-android-256gb-privacy-display-galaxy-ai-ai-camera-super-fast-charging-3.0-durable-battery-2026-black-68103300.html', 'rule': 'jsonld'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-s26-ultra-prix-maroc-ttc-12go-256go', 'rule': 'jsonld'},
        ],
    },
    'galaxy-a57-256go': {
        'label': 'Samsung Galaxy A57 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/samsung-galaxy-a57-8go-256go', 'rule': 'aymen_variant', 'variant': '256GB'},
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/samsung-smartphone-galaxy-a57-5g-256gb-8-ram-awesome-gray-68093133.html', 'rule': 'jsonld'},
        ],
    },
    'iphone-17-256go': {
        'label': 'iPhone 17 256 Go',
        'offers': [
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/apple-iphone-17-256-go-8-go-ram-63-puce-a19-couleur-brume-ios-48-mpx-67559446.html', 'rule': 'jsonld'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-17-prix-maroc-ttc-256go', 'rule': 'jsonld'},
        ],
    },
    'iphone-17-pro-512go': {
        'label': 'iPhone 17 Pro 512 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-17-pro/', 'rule': 'aymen_variant', 'variant': '512GB'},
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/apple-iphone-17-pro-512gb-orange-cosmique-smartphone-5g-lte-ip68-a19-pro-hexa-core-ecran-super-retina-xdr-oled-6.3-pouces-1206-x-2622-nfcbluetooth-6-ios-26-neuf-67405499.html', 'rule': 'jsonld'},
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
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/apple-iphone-18-pro-512gb-argent-silver-neuf-68325209.html', 'rule': 'jsonld'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-18-pro-prix-maroc-ttc-512-go', 'rule': 'jsonld'},
        ],
    },
    'iphone-18-pro-max-512go': {
        'label': 'iPhone 18 Pro Max 512 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-18-pro-max/', 'rule': 'aymen_variant', 'variant': '512GB'},
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/apple-iphone-18-pro-max-512gb-argent-silver-neuf-68325486.html', 'rule': 'jsonld'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-18-pro-max-prix-maroc-ttc-512go', 'rule': 'jsonld'},
        ],
    },
    'galaxy-s26-256go': {
        'label': 'Samsung Galaxy S26 256 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/samsung-galaxy-s26-256go/', 'rule': 'aymen_variant', 'variant': '256GB'},
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/samsung-galaxy-s26-63-12gb-ram-256-gb-rom-sky-blue-67758537.html', 'rule': 'jsonld'},
        ],
    },
    'galaxy-a57-128go': {
        'label': 'Samsung Galaxy A57 128 Go',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/samsung-galaxy-a57-8go-128go/', 'rule': 'aymen_variant', 'variant': '128GB'},
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/samsung-galaxy-a57-5g-128gb-8gb-ram-neuf-gris-68443472.html', 'rule': 'jsonld'},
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
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/apple-iphone-duo-512gb-ciel-nocturne-performance-elegance-et-grande-capacite-de-stockage-68449793.html', 'rule': 'jsonld'},
        ],
    },
    'iphone-17-pro-1to': {
        'label': 'iPhone 17 Pro 1 To',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-17-pro/', 'rule': 'jsonld'},
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/apple-iphone-17-pro-1tb-argent-silver-a19-pro-hexa-core-6.3-inch-neuf-67755540.html', 'rule': 'jsonld'},
        ],
    },
    'iphone-17-pro-max-1to': {
        'label': 'iPhone 17 Pro Max 1 To',
        'offers': [
            {'merchant': 'Aymen Store', 'url': 'https://aymenstore.com/produit/iphone-17-pro-max/', 'rule': 'jsonld'},
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/iphone-17-pro-max-prix-maroc-ttc-1to', 'rule': 'jsonld'},
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/apple-iphone-17-pro-max-1tb-bleu-intense-6.9-inch-neuf-67916430.html', 'rule': 'jsonld'},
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
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/apple-iphone-12-6.1-64gb-4go-vert-41192045.html', 'rule': 'jsonld'},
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
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/samsung-galaxy-s26-fe-5g-8go-ram-256go-ecran-6.7-dynamic-amoled-2x-120hz-exynos-2500-camera-50mp-ois-zoom-optique-3x-4900mah-ip68-pistache-68594149.html', 'rule': 'jsonld'},
        ],
    },
    'galaxy-a07-64go': {
        'label': 'Samsung Galaxy A07 64 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-a07-prix-maroc-ttc-4-go-64-go', 'rule': 'jsonld'},
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/samsung-galaxy-a07-64g-4g-ram-violet-68540387.html', 'rule': 'jsonld'},
        ],
    },
    'galaxy-a07-128go': {
        'label': 'Samsung Galaxy A07 128 Go',
        'offers': [
            {'merchant': 'eZone', 'url': 'https://ezone.ma/produit/samsung-galaxy-a07-prix-maroc-ttc-4-go-128-go', 'rule': 'jsonld'},
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/samsung-smartphone-galaxy-a07-4g-black-4gb-ram-128gb-storage-68075814.html', 'rule': 'jsonld'},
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
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/samsung-smartphone-galaxy-s25-fe-256gb-8gb-ram-68075659.html', 'rule': 'jsonld'},
        ],
    },
    'pixel-11-pro-256go': {
        'label': 'Google Pixel 11 Pro 256 Go',
        'offers': [
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/google-pixel-11-pro-5g-6.3-inch-160mm-256gb-fog-neuf-68331390.html', 'rule': 'jsonld'},
        ],
    },
    'galaxy-a37-256go': {
        'label': 'Samsung Galaxy A37 256 Go',
        'offers': [
            {'merchant': 'Jumia', 'url': 'https://www.jumia.ma/samsung-galaxy-a37-5g-awesome-charcoal-8gb-ram-256gb-storage-6.7-inch-fhd-super-amoled-68253251.html', 'rule': 'jsonld'},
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


class TLSError(Exception):
    pass


_CACHE = {}


def fetch(url):
    if url in _CACHE:
        return _CACHE[url]
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40, context=CTX)
    except ssl.SSLCertVerificationError as e:
        raise TLSError('certificat TLS non verifiable: %s' % e.verify_message)
    except urllib.error.URLError as e:
        if isinstance(getattr(e, 'reason', None), ssl.SSLCertVerificationError):
            raise TLSError('certificat TLS non verifiable: %s' % e.reason.verify_message)
        raise
    out = (r.status, r.read().decode('utf-8', 'replace'))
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


def collect(sku_key):
    sku = SKUS[sku_key]
    out = {'sku': sku_key, 'label': sku['label'], 'offers': []}
    for o in sku['offers']:
        rec = {'merchant': o['merchant'], 'url': o['url']}
        try:
            st, html = fetch(o['url'])
            rec['http'] = st
            if o['rule'] == 'jsonld':
                rec.update(parse_jsonld(html))
                if o['merchant'] == 'Jumia':
                    mw = re.search(r'-lthr -fs16 -pvxs -ubpt">([\d\s.,]+)\s*Dhs', html)
                    if mw:
                        rec['price_before'] = clean_price(mw.group(1))
            else:
                rec.update(parse_aymen_variant(html, o['variant']))
            rec['read_at'] = datetime.datetime.now(TZ).strftime('%Y-%m-%d %H:%M')
            rec['ok'] = rec.get('price') is not None
        except TLSError as e:
            rec['ok'] = False
            rec['dropped'] = 'tls'
            rec['error'] = str(e)[:200]
            rec['read_at'] = datetime.datetime.now(TZ).strftime('%Y-%m-%d %H:%M')
        except Exception as e:
            rec['ok'] = False
            rec['error'] = str(e)[:200]
            rec['read_at'] = datetime.datetime.now(TZ).strftime('%Y-%m-%d %H:%M')
        out['offers'].append(rec)
        time.sleep(2)
    out['collected_at'] = datetime.datetime.now(TZ).strftime('%Y-%m-%d %H:%M')
    out['collected_date'] = datetime.datetime.now(TZ).strftime('%Y-%m-%d')
    return out


def already_collected_today(key):
    """Garde-fou: une seule lecture par fiche produit et par jour."""
    path = os.path.join(SNAP, key + '.json')
    if not os.path.exists(path):
        return None
    try:
        prev = json.load(open(path, encoding='utf-8'))
    except Exception:
        return None
    today = datetime.datetime.now(TZ).strftime('%Y-%m-%d')
    return prev if prev.get('collected_date') == today else None


if __name__ == '__main__':
    os.makedirs(SNAP, exist_ok=True)
    force = '--force' in sys.argv
    keys = [a for a in sys.argv[1:] if not a.startswith('--')] or list(SKUS)
    for k in keys:
        prev = already_collected_today(k)
        if prev and not force:
            print('SKIP %s: deja releve aujourd hui (%s), une seule lecture par jour. --force pour refaire.'
                  % (k, prev.get('collected_at')))
            continue
        if prev and force:
            print('FORCE %s: releve deja fait aujourd hui a %s, nouvelle lecture demandee explicitement.'
                  % (k, prev.get('collected_at')))
        data = collect(k)
        with open(os.path.join(SNAP, k + '.json'), 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        hist = os.path.join(SNAP, 'history', k)
        os.makedirs(hist, exist_ok=True)
        with open(os.path.join(hist, data['collected_date'] + '.json'), 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        print(json.dumps(data, ensure_ascii=False, indent=1))
