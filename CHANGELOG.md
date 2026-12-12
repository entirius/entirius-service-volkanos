# Changelog

All notable changes to this project are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [5.1.0] - 2026-12-12

Platform 5.1.0. Module versions: entirius-django-pim 3.12.0, -matrix 5.2.0, -checkout 10.2.1, -communicator 0.6.0,
-leads 0.6.0, -todo 0.2.0. What each one changes is in its own changelog.

### Added

- Product SEO end to end: `noindex` in PIM, and `canonical_url`, `og_image_url`, `noindex` and `ean` in the v2 products
  of the storefront API (`include=seo` or `include=full`).
- CRM: the contact mode of a company (phone, AI, personal), A/B variants of a rule, the prompt workbench, a daily quota
  of drafts, escalation of a draft, closed days, call results and the team activity report.
- `main/settings_example.py` names the beat entries of leads: `django_leads.draft_waiting` (new) and
  `django_leads.anonymise_inactive`.

### Fixed

- `make first-channel` creates the PIM system features (name, url_key, the SEO fields …), so the product form saves
  every field on a new installation. They were missing: PIM reads `migrate` as the moment to create them, and the first
  channel comes after it.
- Saving a product on one channel no longer drops the overrides other channels hold on an inherited value (pim 3.12.0).
- Mail leaves on Django 6.1 (communicator 0.6.0).
- Security updates in the lock: Django 6.0.11 (nine advisories, one critical), oauthlib 4.0.1 with django-allauth 65.23.1,
  soupsieve 4.1.4 and filelock 4.5.1. The unused, abandoned PyPDF2 is gone (pdf-generator 2.0.1).

### Upgrade

1. Deploy the modules together: leads 0.6.0 needs communicator 0.6.0 and todo 0.2.0, matrix 5.2.0 needs pim 3.12.0.
2. `manage.py migrate`. It also creates the missing PIM system features and reports a feature of another type
   (system check, `entirius_config` area of pim). Leads migration `0023_draft_quota_wait` builds its index
   concurrently on PostgreSQL: run it outside a wrapping transaction.
3. **CRM automation stands still after the upgrade.** Every existing company becomes `personal`. Set the companies
   automation should work to `ai`, in the CMS or with `POST companies/bulk-contact-mode/`. Keep Celery beat stopped from
   the migration until then: a sequence that comes due while its company is not `ai` stops for good.
4. Add the beat entry `django_leads.draft_waiting`, hourly at minute 1; without it a draft that met the daily quota
   waits for good.
5. **Retention of leads is quarterly and runs only after a delivered warning.** A service without
   `entirius-django-notifications` sets `Channel.retention_batch` to `continuous`, or no contact is ever anonymised.
6. Run `manage.py fill-read-model` once per channel: existing products get the SEO fields and `subname` only then.
7. With `VISIBILITY_MECHANISM = 2`, add `canonical_url`, `og_image` and `noindex` to
   `BLACKLISTED_FEATURES_IDX_VISIBILITY` unless the shop should show them in the v1 `attributes/`.
8. Follow-up delays (`days_after_previous`) count open days now, and a phone task closed through the API needs a
   `result`.

## [5.0.1] - 2026-11-29

Platform 5.0.1, a patch. Module versions: entirius-django-matrix 5.1.2, -accounts 6.1.2, -agreements 3.2.1,
-communicator 0.5.1, -contact-forms 4.2.1, -deliverypoints 2.2.2, -email 4.4.1, -faq 2.1.2, -leads 0.5.1, -munin 2.3.3,
-pim 3.11.1, -pricefighter 1.1.2, -pricemanager 4.3.2, -qms 4.1.2, -siteintel 0.3.2.

### Fixed

- Fuzzy search (`MATRIX_FUZZY_SEARCH`) no longer answers 500 on a service without django-lookup (matrix 5.1.2):
  matrix migration `0049` creates the PostgreSQL extension `pg_trgm`, which only lookup's migrations used to create.

### Changed

- The OpenAPI examples of channel identifiers read `example-store`, a neutral name (accounts, agreements,
  communicator, contact-forms, deliverypoints, email, faq, leads, munin, pim, pricefighter, pricemanager, qms,
  siteintel).

### Upgrade

- `manage.py migrate`. The database role needs the right to create the extension: `pg_trgm` is a trusted extension
  from PostgreSQL 13, so the database owner may; a database that has it already is left as it is.

## [5.0.0] - 2026-11-29

Platform 5.0.0. A major release: the lock moves matrix from 4.5.1 to 5.1.1, whose v2 `search/` answers its products in
the shape of `products/` results (a storefront from `entirius-pwa-storefront` commit `807a264` on reads it). Read
"Upgrade" before deploying.

### Added

- Tasks (`entirius-django-todo` 0.1.0, new module in the registry, domain `leads`, queue `todo_default`): tasks with a
  due date about any object, a today list and a due reminder in the bell. Routes under `api/todo/v2/`.
- Back-in-stock alerts (`entirius-django-stock-alerts` 0.1.0, new module in the registry, domain `orders`): a shopper
  asks for one e-mail when a sold-out variant can be bought again; the module sends a signup e-mail, checks the
  saleable quantity of the waited-for variants every 5 minutes, sends the alerts in waves (oldest request first), and
  records the consent and its withdrawal in agreements. Routes under `api/stock-alerts/v2/` (storefront: save, cancel
  by token; admin: demand, requests, CSV export, cancel). `main/settings_example.py` shows the beat entries and the
  link templates.
- Sales CRM: leads 0.5.0 and communicator 0.5.0 (mailboxes per owner, do-not-contact scope, one-click unsubscribe,
  address verification, bulk approval, referral requests). The leads and communicator registry entries list their
  settings. The admin CMS shows the CRM screens from these versions on.
- Checkout 10.2.0: the v2 cart carries a language (`language_code`), decided by the checkout channel's `languages`;
  method names, cart messages, the order and its e-mails follow it. Order confirmation and cancellation e-mails on
  the shared layout of email 4.4.0. A test payment provider `test_gateway`, available only with
  `CHECKOUT_TEST_GATEWAY = True` and `ENVIRONMENT` one of `development`, `local`, `test`.

### Changed

- matrix 5.1.1: v2 `search/` products have the shape of `products/` results (5.0.0); v2 product categories in the
  requested language; JSON and JSON_T9N attributes carry `value_json` and `value: null`; a fill of one product no
  longer reads the whole channel; a product's categories keep their PIM assignment order.
- Retention 0 means "keep everything" in atlas 2.1.1, suppliers 2.1.1, enrichment 2.5.1 and pricefighter 1.1.1;
  atlas and suppliers used to delete every row for `--days 0`.
- checkout 10.2.0: a refused payment entry at order time is a 409 (was a 500); turning a gift rule automatic is a
  400, rules report `not_offerable_reason`, system checks `W003` and `W004`; an automatic gift rule no longer keeps
  other discounts out of the cart.
- munin 2.3.2 reads module versions from the installed distribution; nine integration apps (vault, baselinker,
  getresponse, captcha, regon-api and the four Magento bridges) are listed in the module registry.
- leads 0.5.0: a reversed date range in the funnel report and in history is a 400. accounts 6.1.1: the product
  representation command without `--pim_shop_idx` fills every shop from its own PIM products.
- The AI studio demo profile (`fixtures/common/profile_demo.json`) is brand-neutral: it describes "Example
  Furnishings", a fictitious furniture maker. Same records, sections and rules; three fact ids follow the new text
  (`vacuum_cycles` is now `test_cycles`, `gravity_range` is `load_rating`, `dock_delivery` is `delivery_time`). A
  database seeded earlier keeps its old profile until it is seeded again.

### Modules

utils 2.4.4, email 4.4.0, notifications 0.3.0, matrix 5.1.1, pim 3.11.0, accounts 6.1.1, munin 2.3.2, lookup 0.4.2,
siteintel 0.3.1, communicator 0.5.0, leads 0.5.0, todo 0.1.0 (new), stock-alerts 0.1.0 (new), checkout 10.2.0,
atlas 2.1.1, suppliers 2.1.1, enrichment 2.5.1, pricefighter 1.1.1, contact-forms 4.2.0, contentdb 5.3.4,
deliverypoints 2.2.1, sitemap 4.0.3, returns 4.0.1, reviews 3.0.1, vault 3.0.1, regon-api 3.0.1, captcha 2.0.1,
baselinker 2.0.2, getresponse 3.0.1, accounts-export-to-magento-api 2.0.1, checkout-export-to-magento-api 2.1.1,
checkout-import-from-magento-api 2.0.1, pim-export-to-magento-api 2.1.1; released earlier and new to the lock:
access 1.1.1, agreements 3.2.0, faq 2.1.1, pricemanager 4.3.1, pim 3.7.0–3.10.0, enrichment 2.4.0–2.5.0,
matrix 5.0.0–5.1.0, contentdb 5.3.2–5.3.3, lookup 0.4.1. Each module's CHANGELOG has the details.

### Upgrade

- `manage.py migrate` (new migrations in email, communicator, leads, todo, stock-alerts and others).
- `manage.py fill-read-model` once on every environment after the upgrade (matrix 5.x stops new wrong rows of a
  per-product fill but does not repair the ones 4.5.1 wrote), and deploy a storefront from `807a264` on together with
  this release: an older one shows search results without prices and pictures.
- Every language a storefront serves must be on the checkout channel's `languages` list; otherwise carts fall back to
  the channel's default language.
- `manage.py pim_fill_url_keys` (dry-run first, then `--apply`) fills the product `url_key`s that are missing.
- Leave `CHECKOUT_TEST_GATEWAY` unset in production (system check `W003` warns when it is on outside test
  environments).
- To switch the alerts on: `django_stock_alerts` in `LOCAL_APPS` after `django_matrix`, `manage.py migrate`, a worker
  on the queue `stock_alerts`, the beat entries `django_stock_alerts.check` (300 s) and `django_stock_alerts.retention`
  (daily), `STOCK_ALERTS_PRODUCT_URL` and `STOCK_ALERTS_CANCEL_URL` per channel, `EMAIL_MEDIA_BASE_URL`, a storefront
  token with the scope `stock_alerts.subscribe`, and `manage.py loaddata stock_alerts_agreement` with agreements.
  A service that leaves the app out of `LOCAL_APPS` changes nothing.
- A retention setting of 0 days now keeps everything in atlas, suppliers, enrichment and pricefighter: a deployment
  that relied on 0 to empty a table needs another route.

## [4.3.0] - 2026-11-05

Platform 4.3. Module versions: entirius-django-accounts 6.1.0 (from 6.0.1; 6.0.2 included). Admin CMS 3.5.0.

### Added

- `ACCOUNTS_NATIVE_AUTH_ENABLED` (accounts 6.1.0, default `True`: nothing changes). `False` is for SSO-only
  deployments: customer login, signup, password reset and password change answer 403 `native_auth_disabled`, the CMS
  password login of staff included. Refresh, validate, profile, social login, `api/token/` and the Django admin login
  stay open, and issued sessions live until their refresh token expires.

### Security

- Customer login, signup and password reset are throttled (accounts 6.0.2): over the limit they answer 429 with
  `Retry-After`. Scopes `accounts_login_ip` (30/min), `accounts_signup_ip` (10/hour), `accounts_signup_email`
  (3/hour), `accounts_password_reset_ip` (10/hour), `accounts_password_reset_email` (3/hour), overridable in
  `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]`.

### Fixed

- `create_user` and the Google/Facebook login of a new user no longer crash with `AttributeError` on Django 5
  (accounts 6.0.2).

### Upgrade

- The per-IP throttles read the client address through `django_utils.api.client_ip`. Behind Cloudflare set
  `CLIENT_IP_HEADER = "HTTP_CF_CONNECTING_IP"` (and allow the origin only through Cloudflare); otherwise
  `REMOTE_ADDR` and `DRF_NUM_PROXIES` decide, and every visitor behind a proxy shares one counter. The counters
  live in the default cache: use a shared one (Redis) when the service runs several processes.

## [4.2.1] - 2026-11-04

Module versions: entirius-django-pim 3.6.1, -checkout 10.1.1, -communicator 0.4.1, -munin 2.3.1,
-checkout-export-to-magento-api 2.1.0.

### Security

- PIM, checkout and communicator answer with messages the module writes only; any other exception is a 500
  `INTERNAL_ERROR` with a `debug_id` (CodeQL `py/stack-trace-exposure` closed in all three). Client-visible: a
  foreign error that used to come back as 400 (or 404 in checkout) with its own text is now a 500; refusals the
  modules write keep their status, code and message.

### Fixed

- Configuration health honors silenced Django checks for config checks and probes (munin 2.3.1).
- Orders paid partly or fully with a voucher export to Magento (export 2.1.0: the voucher is an order discount,
  a fully covered order uses `voucher_payment_magento_name`, default `free`).
- PIM: paging parameters are named in their 400; an unknown `file_type` on upload is a 400 (was 500).
- Communicator: a NUL byte in a suppression value is a 400 (was 500).

## [4.2.0] - 2026-11-04

Platform 4.2. Module versions: entirius-django-checkout 10.1.0, -matrix 4.5.1, -pim 3.6.0, -agreements 3.1.0,
-contentdb 5.3.1, -contact-forms 4.1.2, -utils 2.4.3, -checkout-export-to-magento-api 2.0.1.

### Upgrade

- **PayPal:** every PayPal payment method needs `webhook_id` (checkout 10.1.0 refuses notifications without it;
  `django_checkout.W002` warns in config health).
- **Przelewy24:** a method without `crc_key` has its notifications refused (403).
- **Payment return URL:** `PAYMENT_REDIRECT_ALLOWED_HOSTS` must hold the storefront host: checkout validates
  `continue_url` for every method, a wrong value blocks checkout. Storefront: `SITE_URL` on https.
- **Agreements:** set `STOREFRONT_BASE_URL` (agreements 3.1.0 warns while unset).
- **Customer erasure:** after the deploy run `manage.py complete-erasures` and `manage.py scrub-gateway-payloads`,
  both dry-run first, then `--apply`.
- **Discount codes:** a code is unique per channel and currency. No migration: clashes stored before keep working
  and the checkout configuration check lists them in config health; fix them in the CMS.

### Security

- Lock refresh for Dependabot alerts: certifi 2026.10.23, dnspython 2.9.2, filelock 4.2.8, pyasn1 0.6.5,
  virtualenv 21.15.5, pillow 13.0.0. oauthlib stays 3.3.1 (no dependency allows 4.0).


### Changed

- `main/settings_example.py` shows `STOREFRONT_BASE_URL` (django_agreements: the newsletter links, `localhost:3000`
  when unset) and `THUMBS_CONFIG` (django_pim: without it `pim-thumbs-generate` refuses to run and `source_set` carries
  only the original picture).

## [4.1.0] - 2026-10-27

### Added

- `article.cover_brief`: a scene shows the article's advice done right and names the details (position, hold); each
  scene lists 1-3 `must_show` conditions, which the `cover` kind adds to its image prompt.
- `article.keywords` leaves out brand phrases of other companies and the phrases the profile's SEO section never
  targets (`seo.exclude_terms`, filtered from the research by `seo_brief`); own brands stay unless the brief forbids brands.
- `article_workflow.json` gets a cover: brief fields `cover_hint`, `cover_product` (a PIM product, checked at start),
  `cover_text_wanted` + `cover_text`, all four seen only by the cover steps (`x-steps`); step `cover_brief` (worker `article.cover_brief`: three different scene ideas
  with an alt text each, from the edited article, the profile's brand and visual sections and the product's facts)
  and step `cover` (worker `article.cover`, kind `cover`: one 16:9 picture per scene, the operator picks one); the
  document carries the picked cover into the blog tile and `og_image` (`cover_step: cover`). Needs the
  `entirius-django-enrichment` release with kind `cover` and the `entirius-django-contentdb` release that writes the
  cover.
- `article_workflow.json` follows the content-workbench writing process: search phrases first (`seo_brief` with
  `seo_detail: full`), then the interview (questions aimed at the gaps the research found, `min_answers: 1`), a new
  insights step (numbered author, profile and search material with a readable source each, no search volumes,
  dropped items listed, a warning when the answers give nothing usable), the outline assigning insights by number,
  the draft written section by section (worker `article.draft` on kind `sections`, the closing under its own
  heading; its prompt spells out what a draft may add — transitions, scenes, conclusions from the material — and what
  never — facts, mechanisms, signs, tips, the author's setting from general knowledge; thin material = a short section), then the new voice
  and edit passes; metadata and the document read the edited text (`body_step: edit`). One research per run feeds
  every step at cost 0; every step's craft rules say that search research is never the source of a fact. Needs the
  `entirius-django-enrichment` release with kind `sections`, `seo_detail` and `min_answers`.

### Changed

- entirius-django-access 1.1.0: an application key with admin scopes buys a short-lived admin JWT at
  `POST /api/access/v2/token/exchange/` (the access urlconf is already included); `migrate` applies access `0006` and
  `0007`. Integrations stop signing in with a service account password.
- Module releases, all from PyPI (`[tool.uv.sources]` is gone; each module's CHANGELOG has the details): accounts
  6.0.1, checkout 10.0.1, contact-forms 4.1.0, contentdb 5.3.0, contentdb-translator 2.1.1, crypt 2.1.0, email
  4.3.0, enrichment 2.3.0 (kind `sections`, `seo_detail`, `min_answers`), matrix 4.5.0, pim 3.5.0, pim-translator
  2.1.1, qms 4.1.1, sitemap 4.0.2, utils 2.4.0, magento2-sdk2 2.1.0, salesmanago-sdk 2.1.0. What a deployment sees:
  - accounts: a password reset link works once; links sent before the upgrade stop working. Signup confirmation
    proves the mailbox: the signup response no longer carries `confirmation_key`, and a key activates
    only its own customer. Without
    `RESET_PASSWORD_REDIRECT_URL` (or `NEW_ACCOUNT_REDIRECT_URL` with `EMAIL_DOUBLE_OPTIN`) the reset and signup
    calls answer 500 `NOT_CONFIGURED` instead of an unexplained 500, and checks `django_accounts.W001`/`W002` warn;
    see `main/settings_example.py`.
  - checkout: v2 cart writes name why each rejected discount code was rejected (`DISCOUNT_*` details in `_errors`
    next to `ONE_OR_MORE_DISCOUNT_INVALID`); automatic rules take part in priority arbitration whatever codes the
    cart holds; two orders of one channel placed at once no longer fail on the order number.
  - matrix: the product listing stops leaking database connections; `MATRIX_SORT_ATTRIBUTES_BY_CHANNEL_POSITION`
    (default `False`) and `fetch_categories=true` on the v1 product views are new.
  - crypt: a value that no longer decrypts raises `DecryptionError` instead of reading as `""`.
  - email and contact-forms: migration `django_email` 0018 (help text only); notification mails list the form fields.
  - magento2-sdk2: SKUs with a slash are URL-encoded; the Magento host needs Apache `AllowEncodedSlashes NoDecode`.

### Fixed

- `pim.writer` (worker version 2): the meta fields have numeric length ranges, `options.field_limits`
  (`meta_title` 40-60, `meta_description` 120-160 characters). The prose in `field_rules` said "140-160 characters"
  and five meta descriptions written for real products averaged 195 characters, none within 120-160: a model does
  not count. The enrichment `write` kind shows the range next to the field, rewrites a value outside it once, and QA
  flags what is still outside with `LIMIT`; the prose rules stay for the content guidance. Needs the
  `entirius-django-enrichment` release with `field_limits`; an older one ignores the key. The AI studio e2e answers
  with meta texts inside the ranges.
- `article.insights` (worker version 2): the profile insights come only from the facts table of the `company_profile`
  block, each citing the fact's `id` exactly as `(profile fact: <id>)`. With an empty company profile the prompt has
  no such block, and the model used to invent a "From the company profile" section with made-up fact ids built from
  search snippets; now the section is left out, nothing is labelled `profile fact`, and search snippets never become
  profile facts.
- `article.insights` (worker version 3): one list instead of a section per source. The sections and the "5 to 10
  insights" quota pushed the model to fill each section: one operator answer came back as three insights with the
  model's own conclusions labelled as the author's, and profile facts picked up comments from the search research.
  The output is now `# Insights`, the warning line, a `**Direction:**` line and bullets `- I<n> <insight> (<source>)`,
  author material first, then profile facts, the brief and search. Each insight carries exactly one source tag, kept
  in English whatever the text's language (`(author)`, `(profile fact: <id>)`, `(brief)`, `(search: <phrase or
  domain>)`), and says only what that source says; an author point is never credited to the company or a brand. At
  most 10 insights, no minimum, no `Dropped` list; a profile fact only when the article would tell it to the reader as
  part of its argument (a product or company fact that merely touches the topic does not qualify), none is fine.
- `article.keywords` (worker version 3): the results-page notes of the search phrases step were one paragraph (up to
  1185 characters against the 1000 limit), and the model sometimes wrote straight double quotes escaped with a
  backslash. The step's `serp_notes` is now several short labelled lines (primary, secondary and rejected phrases,
  what ranks, people also ask; at most 700 characters), each candidate's note one sentence, and phrases are quoted
  with the quotation marks of the brief's language (`„…”` in Polish).

## [4.1.0rc1] - 2026-10-16

### Changed

- The AI studio module releases: entirius-django-pim 3.5.0rc1, entirius-django-contentdb 5.3.0rc1,
  entirius-django-enrichment 2.3.0rc1, entirius-django-pim-translator 2.1.1rc1 and
  entirius-django-contentdb-translator 2.1.1rc1. The release candidates resolve from their git tags
  (`[tool.uv.sources]`) until the final releases are on PyPI; the final release drops the sources.

### Added

- AI studio seeds in `fixtures/common/`: `profile_demo.json` (company profile of the fictitious Orbital Foundry,
  version 1), `enrichment_workers.json` gains the `pim.writer` / `pim.tagger` workers with the `meta`, `description`
  and `tags` templates (the old `field` workers are inactive), `article_workflow.json` (step workers, templates and
  the `article` workflow: questions → search phrases → outline → draft → metadata → ContentDB document). Every
  worker's model is blank (the toolbox channel's first allowed model). Load with
  `manage.py loaddata fixtures/common/enrichment_workers.json fixtures/common/article_workflow.json fixtures/common/profile_demo.json`;
  `tests/test_enrichment_seeds.py` validates them. The seeds need `entirius-django-enrichment` 2.3.0 (contract A3/A4:
  profile schema, templates, workflows). `profile_demo.json` is for an empty demo database only: it
  writes the instance profile and its version-1 snapshot directly, past `profile_service`, so loading it over a
  profile saved through the API replaces that profile and breaks its version history.
- `tests/test_ai_studio_e2e.py`: the AI studio end to end through enrichment, PIM and ContentDB on a mocked toolbox
  (`mock_toolbox`, no real AI or SEO calls) — product writer with `seo_brief` (proposals per field × language,
  costs, category brief reused, QA number warning), the correction loop up to a promoted profile rule, and the
  article workflow down to an unpublished ContentDB blog-post draft. `respx` joins the dev dependencies (needed by `mock_toolbox`).

## [4.0.1] - 2026-10-13

### Fixed

- `entirius-django-matrix` 4.4.1: products no longer go missing from the storefront API after a seed or a large
  import (two read-model fills of one channel could delete each other's rows). Rows lost on an earlier version come
  back with `python manage.py fill-read-model --channel_idx <channel>`.

## [4.0.0] - 2026-10-12

A major release: `entirius-django-access` is a required dependency, the default authentication is JWT only and the
module keys are access tokens. Read `### Changed` and `### Security` before upgrading.

### Added

- Access wiring: when `entirius-django-access` is importable, `django_access` joins `INSTALLED_APPS`, the
  `AccessGateMiddleware` is appended last to `MIDDLEWARE`, its URLs are mounted (`api/access/v2/`) and the OpenAPI
  document gains the `ApiKeyAuth` scheme on the token-scope routes. The gate runs in its default `enforce` mode;
  environments override `ACCESS_GATE_MODE` in `settings_local`.
- `tests/test_access_routes.py`: every admin route has an access area, the token-scope routes stay outside the admin
  set; `tests/test_access_security.py`: public set untouched (0 queries), admin principal sweep (a token is anonymous
  there), route-map invariants, path mutations, OpenAPI exposure, no `x-api-admin-key` in CORS.
- `DRF_NUM_PROXIES` (settings_local, default None = DRF's behaviour): copied into `REST_FRAMEWORK["NUM_PROXIES"]`
  after the settings_local import, so per-IP throttles trust only that many `X-Forwarded-For` hops. Deployment check
  `volkanos.E001` (Error, tag `entirius_config`, `check --deploy` only) fails whenever it is unset, in any `DEBUG`;
  `0` = no proxy, behind Cloudflare → Caddy → nginx the value is `1`. Every deployment must set it before upgrading.
  `settings_example.py` carries it commented out, so a copied template fails `check --deploy` until it is chosen.
- Service app `apps.platform` (label `volkanos_platform`, no models): the E001 check and the staff login view.
- `tests/test_platform_hardening.py`: proxies, E001, OpenAPI access per principal, the login throttle.

### Changed

- **Breaking:** `entirius-django-access` (1.0.0 or later) is a required dependency. `main/settings.py` enables
  `django_access` in every environment and refuses to start without the package. It was enabled only where the
  package happened to be installed.
- The module floors in `pyproject.toml` are the versions released with this one (the key modules as majors).
- The OpenAPI document and its swagger/redoc UIs are served to staff only (`IsAdminUser`, JWT or Django admin
  session; 401 anonymous, 403 customers) unless `API_SCHEMA_PUBLIC = True` in settings_local.
- OpenAPI: `POST api/token/` and `POST api/token/refresh/` carry the `Authentication` tag (they fell back to the
  default tag). The token views are thin tagged subclasses in `apps/platform/token_views.py`; routes, URL names and
  behaviour are unchanged.
- modules.yaml: no module forces another one any more (`also_enable` is empty for matrix, qms and accounts; the
  modules no longer crash when an optional sibling app is installed but not enabled).

### Security

- `api/token/` counts failed logins per username + address (`AUTH_TOKEN_MAX_FAILURES_PER_USER_IP`, 10) and per
  address (`AUTH_TOKEN_MAX_FAILURES_PER_IP`, 100) within `AUTH_TOKEN_FAILURE_WINDOW_S` (900 s); at the limit it
  answers 429 with `Retry-After`, also for a correct password. Successes are never counted and clear the username +
  address counter; cache keys hold hashes only. Behaviour change for anyone scripting `api/token/` with wrong
  passwords. The counter is access' public `django_access.services.login_guard` (same settings and key shape); without
  `django_access` installed `api/token/` is SimpleJWT's own view, unthrottled. The CMS customer login
  (`customer/tokens/`) is not covered yet (accounts adopts the guard).
- The guard's third counter, failed logins per username from any address (`AUTH_TOKEN_MAX_FAILURES_PER_USER`, 50
  within `AUTH_TOKEN_USER_FAILURE_WINDOW_S`, 3600 s; both declared in `main/settings.py`), applies to `api/token/` unchanged; `Retry-After` is now the
  window of the counter that blocks (the longest when several do), not always `AUTH_TOKEN_FAILURE_WINDOW_S`.
- `REST_FRAMEWORK["DEFAULT_AUTHENTICATION_CLASSES"]` is set to JWT only. It was unset, so DRF's own defaults (session
  and Basic) applied to every view that declares no classes: a public route answered differently for a right and a
  wrong password sent as `Authorization: Basic`, outside the failed-login counters of `api/token/`. Such a view now
  ignores Basic credentials and session cookies. Deployment check `volkanos.E002` (Error, `check --deploy` only) fails
  when `BasicAuthentication` or `SessionAuthentication` is in the defaults; an environment that replaces
  `REST_FRAMEWORK` in settings_local must keep the key. Views that declare their own classes are unchanged, and so
  are the Django admin and the staff-only schema UIs (JWT or admin session, declared).
- The Django admin login form (`admin/login/`) counts on the failed-login counters of `api/token/`: the same limits
  per username + address, per address and per username, and a login blocked on one is blocked on the other (429 with
  `Retry-After`, also for a correct password). The form accepted unlimited guesses, also while `api/token/` was
  blocked. Wired only where `django_access` is installed; no new setting.
### Fixed

- `AUTHENTICATION_BACKENDS` registers `django_accounts.backends.JWTAccessBackend` (before `ModelBackend`) when
  `django_accounts` is installed. Without it the customer Bearer token was never read: `customer/me/`, profile,
  addresses, wishlist, password change, logout, and the checkout/returns/vault customer views answered 401.

## [3.0.1] - 2026-09-30

### Security

- `entirius-django-pim>=3.3.1` — the legacy `/api-viewer/pim/` routes (11, one of them an anonymous PUT that
  overwrote `Attribute.extension`) require a staff JWT.

## [3.0.0] - 2026-09-30

First final release of the 3.0 line: every platform module from PyPI, the leads platform, and the CMS 3.x backend.

### Changed

- `entirius-django-pim>=3.3.0` — required features per feature set (off by default,
  `PIM_ENFORCE_REQUIRED_ON_CREATE` / `PIM_STRICT_CREATE`), declared units of weight/dimensions; migration `django_pim.0063`.
  CMS 3.1.0 detects it and renders required fields on product create.
- `entirius-django-pim-csv>=4.1.0` — optional `required` column in the features-in-feature-sets CSV.
- `entirius-django-pricemanager>=4.2.1` — `manage-pricelists` exits cleanly with no price lists.

### Verified

- Full harness `LOCAL_APPS` (43 apps) on PostgreSQL 16 + pgvector: 515 migrations across 44 apps apply,
  `makemigrations --check` clean, `manage.py check` with only the dev-config warnings rc10 also had; pytest and ruff green.

## [3.0.0rc10] - 2026-09-30

### Security

- PyJWT 2.14.0 (advisories published 2026-09-30, one critical). oauthlib stays at 3.3.1: 4.0.0 would force django-allauth
  back from 65.18 to 65.9 (newer allauth caps oauthlib < 4) — the two medium oauthlib alerts stay open until allauth
  supports oauthlib 4.

## [3.0.0rc9] - 2026-09-30

Leads platform and the CMS 3.0 backend: every module from PyPI, security lock refresh.

### Added

- Leads platform modules from PyPI — `entirius-django-notifications[googlechat]`, `entirius-django-siteintel>=0.2.0`,
  `entirius-django-communicator>=0.3.0`, `entirius-django-leads>=0.3.0` (deps, LOCAL_APPS template entries, guarded URL
  includes); the CMS Leads panel (inbox, review, board, lead types, contacts) runs on them.
- `entirius-django-lookup`, `entirius-django-atlas`, `entirius-django-pricefighter` from PyPI with their routes mounted
  when installed; lookup runtime deps (pgvector, imagehash, rapidfuzz, python-stdnum).

### Changed

- Floors: `entirius-django-munin>=2.2.0` (configuration health `health/`), `entirius-django-email>=4.1.0` (per-channel
  SMTP status and checks), `entirius-django-pim>=3.2.2`, `entirius-django-lookup>=0.3.0`, `entirius-django-contentdb>=5.1.0`,
  utils 2.2.0, pim-csv 4.0.0; path sources removed — every module resolves from PyPI.
- OpenAPI 3.1 schema (Pydantic examples validate); the API version is read from `pyproject.toml`.

### Security

- Lock refresh closing the open Dependabot alerts: anyio 4.14.2, cryptography 50.0.1, Django 6.0.8, Django REST
  framework 3.17.2, sqlparse 0.6.0, soupsieve 2.10. PyPDF2 has no fixed release (abandoned upstream) and stays open.

## [3.0.0rc7] - 2026-07-31

Supplementary Core migrations — contact forms and REGON lookup join the platform.

### Added

- `entirius-django-contact-forms[bookings,google-ads]>=3.0.0` (dep, LOCAL_APPS template entry,
  URL wiring) — contact forms, bookings, leads, ad-conversion uploads; unlocks the CMS
  ContactForms section.
- `entirius-django-regon-api>=3.0.0` (dep, LOCAL_APPS template entry, URL wiring) —
  NIP/REGON lookup against Polish government registries; no models.

## [3.0.0rc6] - 2026-07-31

Module cleanup wave 2 — django-crm withdrawn from the public platform.

### Removed

- `entirius-django-crm` (dep, LOCAL_APPS template entry, URL wiring).

### Changed

- Floor: `entirius-django-getresponse>=3.0.0` — contact carries its own email,
  marketing consent gate reads `django-agreements`.

## [3.0.0rc5] - 2026-07-30

Module cleanup — five modules withdrawn from the public platform.

### Removed

- `entirius-django-pim-export-to-magento-package`, `entirius-django-vat-validator`,
  `entirius-django-pricetuner`, `entirius-django-loyalty`, `entirius-django-checkout-voucher`
  (deps, LOCAL_APPS template entries, URL wiring, voucher signal flag and secrets docs).

### Changed

- Floors: `entirius-django-checkout[qms,vault,returns]>=9.2.0`, `entirius-django-matrix[qms,pricemanager]>=4.2.0`
  (releases without the withdrawn extras).
- Stewardship metadata: maintainers in pyproject, CODEOWNERS, Commit Message Format block in AGENTS.md.

## [3.0.0rc1] - 2026-07-13

Stabilization — dependency floors raised to the patched module releases.

### Changed

- `entirius-django-baselinker>=2.0.1` (fixes NameError on API error paths in the client),
  `entirius-django-accounts>=5.0.1` (fixes broken password-validator help text),
  `entirius-django-omnibus>=3.0.1` (fixes NameError on the pricemanager import fallback),
  `entirius-django-crm>=3.0.1` (newsletter consent and campaign resolution per channel).

## [3.0.0b1] - 2026-07-13

First beta — the full active module dependency graph is adopted from PyPI and verified
(fresh-database migrate plus existing-database upgrade, smoke and HTTP probes).

### Changed

- Development Status classifier: Alpha → Beta. No functional changes since 3.0.0a11.

## [3.0.0a11] - 2026-07-13

Stage 5 — checkout satellites adopted from PyPI (closes the module middle layer).

### Added

- Adopted from PyPI: `entirius-django-checkout-voucher>=2.0.0`,
  `entirius-django-checkout-export-to-magento-api>=2.0.0`,
  `entirius-django-checkout-import-from-magento-api>=2.0.0`, `entirius-django-getresponse>=2.1.0`,
  `entirius-django-returns>=3.0.0`, `entirius-django-omnibus>=3.0.0`, `entirius-django-crm>=3.0.0`,
  `entirius-django-loyalty>=2.0.0`.
- Conditional URL wiring (LOCAL_APPS-gated) for `django_checkout_voucher`, `django_returns`,
  `django_crm` and `django_loyalty` (the export/import satellites, `django_omnibus` and
  `django_getresponse` are command/task/receiver-only — no routes).
- Base settings: `MAGENTO2_URL_FOR_CHECKOUT_EXPORT` / `MAGENTO2_TOKEN_FOR_CHECKOUT_EXPORT`
  (read at import by `django_checkout_export_to_magento_api` tasks; real values per environment)
  and `USE_VALIDATE_VOUCHERS_SIGNAL = True` (routes checkout voucher validation through
  `django_checkout_voucher` signal handlers).
- Per-environment voucher-flow secrets documented in `settings_example.py`:
  `VOUCHER_LOOKUP_HMAC_KEY`, `CRYPT_SALT`.

### Changed

- `entirius-django-checkout` bumped to `>=9.1.0`, extras extended to
  `[qms,vault,vat,pricetuner,returns,voucher]`.

## [3.0.0a10] - 2026-07-12

Stage 5 — checkout core adopted from PyPI.

### Added

- Adopted from PyPI: `entirius-django-checkout[qms,vault,vat,pricetuner]>=9.0.0`.
- Conditional URL wiring (LOCAL_APPS-gated) for `django_checkout` (v1 + v2 API, payment webhooks).

### Changed

- `entirius-django-pricemanager` bumped to `>=4.0.1` (restores the `validate_access_to_price_list`
  re-export in `output.py` that `django_checkout` imports at startup).

## [3.0.0a9] - 2026-07-11

Stage 4 middle layer, wave 4 — adopted from PyPI.

### Added

- Adopted from PyPI: `entirius-django-reviews[magento]>=2.0.0`,
  `entirius-django-matrix[qms,pricemanager,pricetuner]>=4.0.0`.
- Conditional URL wiring (LOCAL_APPS-gated) for `django_reviews` and `django_matrix`.
- `django.contrib.postgres` in base `INSTALLED_APPS` (GinIndex / full-text search in `django_matrix`).

## [3.0.0a8] - 2026-07-11

Stage 4 middle layer, wave 3 — adopted from PyPI.

### Added

- Adopted from PyPI: `entirius-django-accounts-export-to-magento-api>=2.0.0`,
  `entirius-django-pricetuner>=2.0.0`, `entirius-django-vault>=2.0.0`.
- Conditional URL wiring (LOCAL_APPS-gated) for `django_vault` (`django_accounts_export_to_magento_api`
  and `django_pricetuner` are admin/command-only — no routes).

## [3.0.0a7] - 2026-07-11

Stage 4 middle layer, wave 2 — adopted from PyPI.

### Added

- Adopted from PyPI: `entirius-django-accounts[pim]>=5.0.0`, `entirius-django-suppliers[qms]>=2.0.0`,
  `entirius-django-contentdb-translator>=2.0.1`, `entirius-django-sitemap[pim,contentdb,faq]>=4.0.0`.
- Conditional URL wiring (LOCAL_APPS-gated) for `django_accounts`, `django_suppliers` and
  `django_contentdb_translator` (`django_sitemap` is worker-only — no routes).
- Base settings required by `django_accounts`: `PRIVATE_DIR`, `MIGRATION_0023_MECHANISM`,
  `JWT_SECRET` (defaults to `SECRET_KEY`, override per environment).

## [3.0.0a6] - 2026-07-11

Stage 4 middle layer, wave 1 — adopted from PyPI.

### Added

- Adopted from PyPI: `entirius-django-baselinker>=2.0.0`, `entirius-django-crypt>=2.0.0`,
  `entirius-django-enrichment>=2.0.0`, `entirius-django-contentdb>=5.0.0`.
- Conditional URL wiring (LOCAL_APPS-gated) for `django_enrichment` and `django_contentdb`
  (`django_baselinker` ships empty urlpatterns, `django_crypt` has no routes).

## [3.0.0a5] - 2026-07-10

Stage 4 leaves — remaining Django leaf modules adopted from PyPI.

### Added

- Adopted from PyPI: `entirius-django-vat-validator>=2.0.0`, `entirius-django-faq>=2.0.0`,
  `entirius-django-munin>=2.0.0`, `entirius-django-captcha>=2.0.0`, `entirius-django-agreements>=2.0.0`,
  `entirius-django-deliverypoints>=2.0.0`, `entirius-django-qms>=4.0.0`, `entirius-django-email>=4.0.0`.
- Conditional URL wiring (LOCAL_APPS-gated) for `django_vat_validator`, `django_faq`, `django_munin`,
  `django_agreements`, `django_deliverypoints`, `django_qms`, `django_email`
  (`django_captcha` exposes a decorator only — no routes).

## [3.0.0a4] - 2026-07-10

Stage 3 complete — django-pim satellites and their dependencies adopted from PyPI.

### Added

- Adopted from PyPI: `entirius-django-pricemanager>=4.0.0`, `entirius-django-utils-translator>=2.0.0`,
  `entirius-django-pim-csv>=3.0.0`, `entirius-django-pim-translator>=2.0.0`,
  `entirius-django-pim-export-to-magento-api>=2.0.0`, `entirius-django-pim-export-to-magento-package>=2.0.0`.
- Conditional URL wiring for `django_pricemanager` and `django_pim_translator` (LOCAL_APPS-gated).
- Base settings required by the new modules: `DATA_DIR`, `EXPORT_DIR`, `BI_ENVIRONMENT`,
  `BI_BUSINESS_UNIT`, `T9N_DEFAULT_LANG`.

### Changed

- `entirius-django-regional` floor raised to `>=2.0.1` (postgres pk-sequence fix after seeded data).

## [3.0.0a3] - 2026-07-09

Stage 2/3 core — Django modules adopted from PyPI.

### Added

- Adopted from PyPI: `entirius-django-regional>=2.0.0`, `entirius-django-utils>=2.0.0`,
  `entirius-django-pim>=3.0.0`; per-environment `LOCAL_APPS` (settings_local) with conditional
  `django_pim.urls` include; `MEDIA_*`/`TMP_DIR` in base settings.

## [3.0.0a2] - 2026-07-06

Stage 1 complete — all Python leaf modules (libraries and SDKs) adopted from PyPI.

### Added

- Adopted Stage 1 leaf libraries from PyPI (>=2.0.0): `entirius-py-bievents`,
  `entirius-py-graylog-json-formatter`, `entirius-py-int-enum-choices`,
  `entirius-py-lockfile`, `entirius-py-idx-normalizator`, `entirius-py-process-logger`,
  `entirius-py-image-transformations`, `entirius-py-pdf-generator`.
- Adopted Stage 1 payment SDKs from PyPI (>=2.0.0): `entirius-py-payu-sdk`, `entirius-py-paypal-sdk`,
  `entirius-py-autopay-sdk`, `entirius-py-przelewy24-sdk`, `entirius-py-paynow-sdk`.
- Adopted Stage 1 integration SDKs from PyPI (>=2.0.0): `entirius-py-magento2-sdk`,
  `entirius-py-magento2-sdk2`, `entirius-py-synerise-sdk`, `entirius-py-salesmanago-sdk`,
  `entirius-py-edrone-sdk`; `entirius-py-get-response-sdk` (>=3.0.0).

### Changed

- Hardened gitleaks guard: canonical forbidden-names blocklist required (pre-commit + `make check`).

## [3.0.0a1] - 2026-07-01

First public pre-release of the Volkanos service. Alpha — modules land stage by stage;
`3.0.0` final ships with all modules in.

### Added

- Base Django + DRF service skeleton (Stage 0): settings, URL routing,
  OpenAPI schema via drf-spectacular (schema / Swagger UI / ReDoc).
- Toolchain: uv (env + lock), ruff (lint + format), hatchling (build), pytest (+ pytest-django).
- Makefile task runner: prod-safe (`health`, `check`, `test`) and dev-only verbs
  (`init`, `reset-db`, `reinstall`, `rebuild`, `test-users`) guarded by `ENVIRONMENT`.
- CI (GitHub Actions): lint + test + secret-scan (gitleaks).
- MPL 2.0 license with per-file headers; pre-commit (ruff + license header + gitleaks).
