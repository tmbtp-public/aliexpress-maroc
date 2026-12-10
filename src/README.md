# Source du site et du collecteur de prix

Ce dossier contient les fichiers qui generent le site publie a la racine de ce depot.

- `run.py` reconstruit toutes les pages HTML dans `dist/` (ici, la racine du depot) a partir de
  `build.py` (gabarit, navigation, CSS) et des fichiers `part*.py` (contenu des pages).
- `part6.py` genere les pages du comparateur a partir des instantanes JSON de `prices/`.
- `collect.py` releve les prix sur les fiches produits des marchands et ecrit un instantane date
  par modele (`prices/<modele>.json`, plus un historique par jour).
- `push_all.py` publie le contenu du dossier sur GitHub.

## Relever les prix et republier

    python3 collect.py          # un releve par fiche produit, une fois par jour
    python3 run.py              # reconstruit les pages
    python3 push_all.py         # publie

`collect.py` s'identifie comme `TMBTP-PriceBot/1.0` avec l'adresse de contact du site, fait une
seule requete par fiche produit et par jour, et n'ouvre jamais de page de recherche. Un marchand
qui repond 403 ou qui bloque la lecture est retire de la liste, sans contournement.

`push_all.py` lit un jeton GitHub dans `/tmp/token_raw.txt` (non versionne).
