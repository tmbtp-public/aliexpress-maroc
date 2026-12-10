# RUNBOOK: daily price collection for the Morocco phone comparator

This repo publishes two things from one GitHub Pages site (`aliexpress.tmbtpstudio.com`):

- the AliExpress guides (static pages, hand-written in `src/part1.py` ... `src/part5.py`);
- the phone price comparator, generated from dated price snapshots (`src/part6.py` + `prices/*.json`).

This runbook covers the comparator only. Someone who has never seen this work should be able to run
it from here.

## What the pieces are

| File | What it does |
|---|---|
| `src/collect.py` | Visits one product page per merchant per model and writes a dated snapshot to `prices/<sku>.json` (and a copy under `prices/history/<sku>/<date>.json`). |
| `src/skus.json` | The SKU mapping table: one entry per model, with the exact product URL at each merchant and the extraction rule. This is the file to edit when adding a model. |
| `src/part6.py` | Builds one page per model plus the index, from the snapshots. No price is typed by hand. |
| `src/run.py`, `src/build.py`, `src/part*.py` | Build the whole site into `dist/`. |
| `src/push_all.py` | Uploads everything in `dist/` to the GitHub repo through the contents API. |
| `prices/*.json` | The snapshots that were used to build the pages currently live. Public on purpose: the price history is auditable. |

## Ground rules (do not break these)

1. **Identify the bot.** Every request carries
   `User-Agent: TMBTP-PriceBot/1.0 (+https://aliexpress.tmbtpstudio.com/contact.html)`.
   Jumia's robots.txt permits scraping only by a bot that clearly identifies itself and its owner.
2. **One request per product page per day.** The collector sleeps between requests and never retries in a loop.
3. **Never open a search page or a listing page.** Jumia's robots.txt disallows `/*q=` and `*/catalog/`.
   The collector reads product pages only, found through the sitemaps.
4. **Respect robots.txt per host** before adding a merchant. If it returns 403 or blocks the bot, the
   merchant is dropped and the drop is stated on the pages. No workarounds, no proxies, no Cloudflare games.
5. **No substitution.** A page compares one exact model and capacity. If a merchant does not carry it,
   its row is absent and the page says so. Never fill the row with a different phone, capacity or condition.
6. **No invented or estimated prices.** The number published is the number read, with the hour of the read.
7. **TLS is verified, always.** `collect.py` uses `ssl.create_default_context()` with verification left on and
   `check_hostname` untouched. There is no fallback that disables it. If a merchant's certificate cannot be
   verified, the fetch raises `TLSError`, that merchant is dropped for the day (`"dropped": "tls"` in the
   snapshot) and named on the model page next to the other dropped merchants. A price is only published when
   it was read over a verified connection. The GitHub Actions job runs this same collector, so the rule
   holds there too.

## Daily run: GitHub Actions (this is the normal path)

The collection, rebuild and publish run **inside the repository**, on a schedule, with no personal
credential:

- Workflow source: `src/workflow/collect-prices.yml` in this repo. It has to be copied to
  `.github/workflows/collect-prices.yml` to become active: the token used to publish this site has the
  `repo` scope only, and GitHub refuses to create files under `.github/workflows/` with a token that lacks
  the `workflow` scope. Either add the `workflow` scope to that token, or paste the file once in the GitHub
  UI (Add file -> Create new file -> path `.github/workflows/collect-prices.yml`, content copied from
  `src/workflow/collect-prices.yml`).
- Runs page: `https://github.com/tmbtp-public/aliexpress-maroc/actions/workflows/collect-prices.yml`
- Schedule: `0 7 * * *` UTC = **08:00 Casablanca** (Morocco is UTC+1 all year).
- Credential: the repository's own `GITHUB_TOKEN` with `permissions: contents: write`. No personal
  token is used and none should ever be added.

What the workflow does, in order: checkout -> copy `src/*.py` and `prices/` into a scratch directory ->
`python3 collect.py` -> `python3 run.py` -> `python3 ci_check.py fresh` (fails if no snapshot carries
today's date or if no price was read) -> copy the generated pages to the repo root and the snapshots to
`prices/` -> commit and push -> wait for the Pages build and run `python3 ci_check.py live <date>`, which
fails the job if the live site does not yet show today's snapshot.

GitHub Pages then republishes the branch automatically (the repo root is the site). A red run means the
site still shows the previous day's dated prices, which is the honest failure mode: the dates on the page
are always the dates the prices were read.

Note: GitHub disables scheduled workflows in repositories with no activity for 60 days. If the schedule
stops firing, open the Actions tab and re-enable it (or push any commit).

## Manual run (debugging only, about 3 minutes)

Use this when the workflow fails and you need to see why, or when adding a model. It runs in the
workspace box with Python 3 standard library only.

```bash
# 0. Restore the sources and the last snapshots
mkdir -p /tmp/site && cd /tmp/site
for f in build.py run.py push_all.py ci_check.py part1.py part2.py part3a.py part3b.py part5.py part6.py collect.py skus.json; do
  curl -sL "https://aliexpress.tmbtpstudio.com/src/$f" -o "$f"
done
mkdir -p prices
for f in $(curl -s https://api.github.com/repos/tmbtp-public/aliexpress-maroc/contents/prices | python3 -c "import sys,json;print(' '.join(x['name'] for x in json.load(sys.stdin) if x['name'].endswith('.json')))"); do
  curl -sL "https://aliexpress.tmbtpstudio.com/prices/$f" -o "prices/$f"
done

# 1. Collect today's prices (skips any model already read today)
python3 collect.py

# 2. Check before publishing anything
python3 ci_check.py fresh /tmp/site/prices

# 3. Rebuild
python3 run.py            # prints "pages: N" and "broken internal links: []"
```

Publishing by hand (`python3 push_all.py`) needs a GitHub token with `contents:write` in
`/tmp/token_raw.txt`. That is for a human/agent bootstrap only: the daily job must not depend on it, and
no personal token belongs in the repo or in the workflow.

## The same-day guard

`collect.py` refuses to read a product twice in one day:

- On start it reads `prices/<sku>.json`; if `collected_date` is today, the model is **skipped** and the
  script prints `SKIP <sku>: deja releve aujourd hui (<heure>)`.
- A deliberate second read requires `--force`, which prints `FORCE <sku>: ...` so it is visible in the log.

**When a same-day re-run is allowed:** only when the earlier run *failed* for that model, meaning the
snapshot has no price (`"ok": false`) or the run crashed before writing it. Then run
`python3 collect.py --force <sku>`. Never use `--force` to refresh a price that was read successfully:
that breaks the one-request-per-product-per-day rule the merchants' robots files condition our access on.
The scheduled workflow never passes `--force`, so a second trigger on the same day re-publishes the same
snapshots and reads nothing.

## What "clean" looks like

- `collect.py` prints a JSON block per model, every offer with `"ok": true` and a price.
- `run.py` prints `pages: 24` (or more, as models are added) and `broken internal links: []`.
- `push_all.py` prints `ok N err 0`.
- Every live page shows the day's date and an hour next to each price, and the index lists the models
  with the cheapest price and the merchant.

If any of that is not true, **do not publish**: a page with a stale price presented as today's is worse
than a page with yesterday's date on it.

## When a merchant breaks

**A merchant's certificate stops verifying.** The offer is marked `"dropped": "tls"` and the page names it.
Do not add `verify_mode=CERT_NONE` or `check_hostname=False` to get around it: drop the merchant instead and
say so.

**A merchant starts returning 403, a challenge page, or an empty page.**
1. Check its robots.txt first (`curl -s https://<merchant>/robots.txt`).
2. If the block is deliberate, remove that merchant from every entry in `src/skus.json`, note it in the
   "Pourquoi seulement ces marchands" section of `src/part6.py`, rebuild and publish. Do not try another
   user-agent, a proxy or a different route.
3. If it is a temporary error (500, timeout), skip that merchant for the day: its row disappears from the
   page automatically because the offer has `"ok": false`.

**A merchant changes its page markup and the price comes back null.**
1. Fetch the page once by hand and look for the structured data:
   `curl -s <product url> | grep -o '<script type="application/ld+json".*' | head -c 2000`.
2. Jumia and eZone are read from `Product.offers.price` in that JSON-LD. If they moved the price
   elsewhere, fix `parse_jsonld()` in `collect.py`.
3. Aymen Store publishes no per-capacity price in JSON-LD: the price is read from its
   `data-opt="Stockage" data-val="256GB"` row (label + amount) and cross-checked against the
   `data-pprice` block. If that markup changes, fix `parse_aymen_variant()`.
4. Re-run `collect.py` for the affected model only: `python3 collect.py iphone-18-pro-256go`.
5. If the price cannot be read reliably, drop the offer rather than publishing a guess.

## Adding a model

1. Find the product page at each merchant (sitemap, not the site search):
   - Jumia: `https://static.jumia.ma/products-sitemap-1.xml.gz` ... `-78` (URLs end in an id, product pages are `*.html`).
   - eZone: `https://ezone.ma/sitemap-products.xml` (product pages are `/produit/<slug>`).
   - Aymen Store: `https://aymenstore.com/sitemap-aymen.xml` (product pages are `/produit/<slug>/`).
2. Open each candidate once and confirm the page's own product name matches the exact model **and capacity**.
   A "Max", a bigger capacity or a "remis à neuf" is a different product.
3. Add the entry to `src/skus.json` (key: `<model>-<capacity>go`, `rule`: `jsonld` for Jumia/eZone,
   `aymen_variant` with `variant: "256GB"` for Aymen Store). Mirror it in `SKUS` in `collect.py`
   (the two are the same data; `skus.json` is the readable copy).
4. `python3 collect.py <new-key>` then `python3 run.py`, check the new page, publish (commit the
   snapshot and the new page; the next scheduled run keeps it fresh).

## Known failure modes

- **First Pages build after a multi-file commit fails, a later one succeeds.** Check
  `GET /repos/tmbtp-public/aliexpress-maroc/pages/builds` before concluding anything is broken.
- **New files can 404 for a minute or two** after the push while the build finishes. Re-check before
  re-uploading.
- **The GitHub token expires.** `push_all.py` will print `PUTFAIL ... 401`. A new fine-grained token with
  `contents:write` on `tmbtp-public/aliexpress-maroc` has to be placed in `/tmp/token_raw.txt`.
- **Aymen Store single-variant pages** have no capacity selector; the collector falls back to the
  displayed price and marks the row `prix unique, pas de sélecteur de capacité`. That note is shown on the page.

## Reporting

Each morning, report to the parent agent: how many models were collected, any merchant that failed and
why, the new index URL, and anything a human should look at (an unusually wide spread, a merchant that
started blocking, a model that disappeared from a merchant's catalogue). Do not report a run as clean
unless the checks under "What clean looks like" all passed.

## Merchant terms: what each one actually says

A robots.txt file is not permission to collect and republish prices. These are the clauses we checked on
10 December 2026, read on the merchant's own site.

**Jumia: withdrawn.** `pay.jumia.ma/cms/customers-terms-and-conditions.html` forbids, in its list of
prohibited conduct: "mener des activites de collecte de donnees systematiques ou automatisees (y compris,
sans limitation, le grattage, l'exploration de donnees, l'extraction de donnees et la collecte de donnees)
sur ou en relation avec notre site Web sans notre consentement ecrit expres", and separately "acceder a
notre site Web ou interagir autrement avec lui a l'aide de tout robot, araignee ou tout autre moyen
automatise, sauf a des fins d'indexation des moteurs de recherche". robots.txt is honoured separately and
does not grant that written consent. Jumia is out of the collector (`EXCLUDED_MERCHANTS` in `collect.py`,
plus the offers removed from `SKUS`) and out of the site. The raw snapshots stay in git history; the copies
published under `/prices/` had their Jumia offers stripped and carry a note saying so.

**eZone: kept.** `https://ezone.ma/cgv` has 11 articles (objet, produits et prix, commande, paiement,
livraison, garantie, droit de retour, responsabilite, donnees personnelles, litiges, contact) and no clause
on automated access, data collection or reuse of its content. Nothing forbids reading a product page and
quoting its published price. Re-read this file before adding any new collection.

**Aymen Store: kept.** `https://aymenstore.com/conditions-generales` is a customer FAQ (order, cancellation,
configuration, delivery, payment) with no clause on automated access or reuse either. It does say something
our rule already respects: "Pour les produits proposes en plusieurs capacites ou puces, le prix affiche est
le prix de depart. Le prix exact de votre configuration vous est confirme sur WhatsApp avant la livraison."
That is exactly why a single displayed price is never attributed to a capacity: the merchant says himself
that it is only a starting price.

## State at handover (10 December 2026)

Written for an agent that can only read and report.

**What is live**

- Site: http://aliexpress.tmbtpstudio.com (GitHub Pages, repo `tmbtp-public/aliexpress-maroc`, `main`, root `/`).
- 83 pages: 15 comparison pages (`/comparateur-<sku>.html`, two merchants each), 49 single-merchant price
  pages (`/prix-<sku>.html`), the section index `/prix-un-seul-marchand.html`, the comparator index
  `/comparateur-telephones.html`, the guides, and this file. `sitemap.xml` carries 83 URLs.
- Two merchants only: Aymen Store and eZone. Jumia was withdrawn on 10 December 2026 (see above).
- `src/collect.py` holds 64 models. One HTTP request per product page per run (in-memory cache per URL).
- Daily collection: `.github/workflows/collect-prices.yml`, id `447721407`, cron `0 7 * * *` (07:00 UTC),
  also `workflow_dispatch`, publishing with the repository's own `GITHUB_TOKEN`.

**What is unfinished**

1. Three models have no price because Aymen Store timed out during the night of 9-10 December:
   `pixel-10-pro-128go`, `pixel-10-pro-256go`, `pixel-10-pro-xl-256go`. Retry on another day, one page at
   a time, 15-20 seconds apart. If Aymen Store times out again, stop for the day.
2. No HTTPS certificate has been issued for the domain yet; the site answers on http. Check it without any
   credential: `curl -sI https://aliexpress.tmbtpstudio.com/` and
   `echo | openssl s_client -connect aliexpress.tmbtpstudio.com:443 -servername aliexpress.tmbtpstudio.com 2>/dev/null | openssl x509 -noout -subject`.
   `CN = *.github.io` means GitHub has not issued the custom-domain certificate; `CN = aliexpress.tmbtpstudio.com`
   means it has. Enforcing HTTPS needs an authenticated Pages API call; report instead of forcing.
3. Models read and deliberately not published, because no price could be attributed to the exact capacity
   or no merchant published one: iPhone 15, 15 Plus, 14, 14 Plus (single starting price, no capacity
   selector), iPhone 15 Pro, 15 Pro Max, 14 Pro, Galaxy S25, Galaxy S24 Ultra (no price published),
   iPhone 17 Pro Max 2 To (eZone returns 0, out of stock). Not bugs: the capacity rule is the point.
4. The classic GitHub token used for the 9-10 December uploads was revoked at handover. `push_all.py` will
   fail with `PUTFAIL ... 401`; the workflow's own token is what publishes now.

**Exact steps for the three Pixel retries**

```
cd /tmp/site
python3 -c "import json;p='expand2_state.json';s=json.load(open(p));[s.pop(k,None) for k in ['pixel-10-pro-128go','pixel-10-pro-256go','pixel-10-pro-xl-256go']];json.dump(s,open(p,'w'),indent=1)"
python3 -u expand2.py 60
python3 assemble2.py
rm -f dist/*.html && python3 run.py
python3 push_all.py
```

A model that times out stays `DROP` in `expand2_state.json` and nothing is published. That is the correct
outcome, not a failure to work around.
