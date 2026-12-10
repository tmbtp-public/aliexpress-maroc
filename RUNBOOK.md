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

- Workflow source: `src/workflow/collect-prices.yml` is the readable copy. The active file is
  `.github/workflows/collect-prices.yml` (workflow id `447721407`), installed on 10 December 2026 through
  the GitHub web UI. Editing the active file from the browser is the supported way to change it; a personal
  token with the `workflow` scope is not needed and none should be created.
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
no personal token belongs in the repo or in the workflow. As of 10 December 2026 that token is revoked, so
publishing happens either through the workflow or through the browser (see "How to relaunch the daily run
by hand").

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
- `run.py` prints `pages: 86` (or more, as models are added) and `broken internal links: []`.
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

## State at handover (10 December 2026, 09:00 UTC)

Written for an agent that can read and report, and that may have the browser but no token.

**What is live**

- Site: https://aliexpress.tmbtpstudio.com (GitHub Pages, repo `tmbtp-public/aliexpress-maroc`, branch
  `main`, folder `/`). HTTPS is enforced: `http://` answers a 301 to `https://`. Certificate issued on
  10 December 2026 by Let's Encrypt, `CN = aliexpress.tmbtpstudio.com`, valid to 10 March 2027.
- 86 pages: 17 comparison pages (15 that compare two merchants, plus the comparator index and the
  single-merchant index), 52 single-merchant price pages, the guides, and this file. `sitemap.xml` carries
  86 URLs.
- Two merchants only: Aymen Store and eZone. Jumia was withdrawn on 10 December 2026 (see above).
- `src/collect.py` holds 67 models; 64 of them have at least one offer. One HTTP request per product page
  per run.
- Daily collection: `.github/workflows/collect-prices.yml`, id `447721407`, cron `0 7 * * *` (07:00 UTC =
  08:00 Casablanca), plus `workflow_dispatch`. It publishes with the repository's own `GITHUB_TOKEN`.

**The two facts about the schedule, kept separate**

1. *Does the workflow run end to end when it is launched by hand?* Yes, as of 10 December 2026. The first
   hand launch (run `48509173021`, 08:54 UTC) failed at `python3 run.py` because `src/part7.py` was missing
   from the repository; the file was added at 09:01 UTC and the launch repeated (run `48510488132`,
   09:02 UTC), which ended green: collect, rebuild, commit `16d5253`, Pages build, then the live check that
   the site carries today's date. The site now shows a reading of 10 December 2026 at 09h0x for the models
   read by that run, and 01h18 for the 13 that had already been read that morning.
2. *Does the cron fire on its own?* Only the clock proves this. The workflow was created on 10 December at
   00:30 UTC; at 09:05 UTC the only runs were the hand launches, so nothing was proven yet. GitHub can take
   a while to start honouring a new schedule. Check at 07:30 UTC the next morning: if no run with event
   `schedule` exists for that morning, the schedule is not working, and the fix is to re-register the file
   from the browser (open `.github/workflows/collect-prices.yml`, change one character, commit to `main`)
   and watch the following morning. Never add a personal token for this.

**How to relaunch the daily run by hand, without a token**

1. Open `https://github.com/tmbtp-public/aliexpress-maroc/actions/workflows/collect-prices.yml` in the cloud
   browser, signed in as `tmbtp-public`.
2. Click **Run workflow** on the right, leave "Use workflow from: main", then click the green **Run workflow**
   in the dialog. The page answers "Workflow run was successfully requested."
3. The run needs about 3 minutes to collect and rebuild, then up to 4 more minutes waiting for the Pages
   build and the live check. Green means the live site carries today's snapshot.
4. Nothing to revoke afterwards: the commit is made with the repository's `GITHUB_TOKEN`, not with a
   personal credential.

**What is unfinished, and the traps already met**

1. `src/part7.py` was missing from the repository, so every workflow run died at `python3 run.py` with
   `FileNotFoundError: 'part7.py'`. Added on 10 December 2026 at 09:01 UTC, byte-identical to the local
   copy. Watch the first run after it.
2. The repository's `prices/` folder held only 13 snapshots, so a workflow run re-reads the other ~54
   models. Nothing is wrong with the prices, but a second run on the same day reads those product pages a
   second time, which the one-request-per-product-per-day rule exists to avoid. The green run of 09:02 UTC
   committed every snapshot, so `prices/` now holds 68 files and the next run will read nothing twice.
3. Models read and deliberately not published, because no price can be attributed to the exact capacity or
   no merchant publishes one: iPhone 15, 15 Plus, 14, 14 Plus, iPhone 15 Pro, 15 Pro Max, 14 Pro, Galaxy S25,
   Galaxy S24 Ultra, iPhone 17 Pro Max 2 To. Not bugs: the capacity rule is the point.
4. The classic GitHub token used for the 9-10 December uploads was revoked on 10 December at 08:40 UTC;
   `GET /user` with it returns 401. `push_all.py` cannot publish any more. Publishing is the workflow or the
   browser, nothing else.

**Reading one model again by hand**

```
cd /tmp/build            # scratch copy: src/*.py and prices/ side by side
python3 collect.py <sku> --force
```

`--force` is only for a snapshot that failed earlier that day, never to refresh a good price. Publishing
that single snapshot needs a credential the repository does not have any more: the workflow skips models
already read that day, so the honest route is to let the next morning's run publish it.
