# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

"""
Template for the REQUIRED per-environment config - copy to main/settings_local.py.

settings_local.py is gitignored; the service refuses to boot without it
(no explicit env type, DB and secret key means the environment was never
consciously configured). Must define: ENVIRONMENT, SECRET_KEY, DATABASES.
"""

import dj_database_url
from decouple import config

from .settings import BASE_DIR

# Marks this as a dev box; unblocks dev-only Makefile targets (guard-dev). Keep in .env too.
ENVIRONMENT = "development"

SECRET_KEY = "django-insecure-dev-only-change-me"
DEBUG = True
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
# X-Forwarded-For hops in front of the app (0 = none); unset fails check --deploy (volkanos.E001) — choose it.
# DRF_NUM_PROXIES = 0

# DATABASE_URL drives the engine (e.g. postgres under entirius-zeno / CI);
# bare local dev falls back to sqlite.
DATABASES = {
    "default": dj_database_url.parse(
        config("DATABASE_URL", default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}"),
    )
}

# Volkanos modules adopted in THIS environment (entirius-django-* app labels), the full set in
# the order of modules.yaml (order matters: every module after the modules it requires):
# BEGIN generated from modules.yaml (make settings-example)
# LOCAL_APPS = [
#     "django_regional",
#     "django_utils",
#     "django_utils.toolbox",
#     "django_utils_translator",
#     "django_pim",
#     "django_pricemanager",
#     "django_atlas",
#     "django_pricefighter",
#     "django_lookup",
#     "django_notifications",
#     "django_todo",
#     "django_siteintel",
#     "django_pim_csv",
#     "django_pim_translator",
#     "django_pim_export_to_magento_api",
#     "django_faq",
#     "django_munin",
#     "django_captcha",
#     "django_agreements",
#     "django_deliverypoints",
#     "django_qms",
#     "django_email",
#     "django_communicator",
#     "django_leads",
#     "django_contact_forms",
#     "django_regon_api",
#     "django_baselinker",
#     "django_crypt",
#     "django_enrichment",
#     "django_contentdb",
#     "django_accounts",
#     "django_suppliers",
#     "django_contentdb_translator",
#     "django_sitemap",
#     "django_accounts_export_to_magento_api",
#     "django_vault",
#     "django_reviews",
#     "django_matrix",
#     "django_checkout",
#     "django_checkout_export_to_magento_api",
#     "django_checkout_import_from_magento_api",
#     "django_getresponse",
#     "django_returns",
#     "django_omnibus",
#     "django_stock_alerts",
# ]
# django_access is added by main/settings.py in every environment (a required dependency)
# END generated
LOCAL_APPS: list[str] = []

# CRYPT_SALT — Fernet key for django_crypt encrypted fields, generate with:
#   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# CRYPT_SALT = "change-me-valid-fernet-key"

# django_accounts: storefront pages the customer mails link to (?key=... is appended). Unset, the system checks
# warn (django_accounts.W001/W002) and customer/password/reset/ (and signup with EMAIL_DOUBLE_OPTIN) answer 500
# NOT_CONFIGURED. CMS_RESET_PASSWORD_REDIRECT_URL is the admin CMS page for a staff reset link.
# RESET_PASSWORD_REDIRECT_URL = "https://shop.example.com/reset-password"
# NEW_ACCOUNT_REDIRECT_URL = "https://shop.example.com/account/confirm"
# CMS_RESET_PASSWORD_REDIRECT_URL = "https://cms.example.com/password-reset"

# django_agreements: the storefront the newsletter confirmation and unsubscribe links point at. Unset, they point at
# the development default http://localhost:3000.
# STOREFRONT_BASE_URL = "https://shop.example.com"

# django_pim: thumbnails made by pim-thumbs-generate, as (width, height, transform method, format, quality). Unset, the
# command refuses to run and the API's source_set carries only the original picture.
# THUMBS_CONFIG = [(size, size, "resize ratio, white", "webp", 90) for size in (160, 320, 768, 1024, 1400)]

# Celery (module workers: QMS quantities, PIM thumbnails, pricemanager pricelists).
# The app lives in main/celery.py and reads CELERY_-prefixed keys from settings;
# REDIS_URL additionally feeds the celery_once backend used by some module tasks.
# CELERY_BROKER_URL = "amqp://guest:guest@localhost:5672//"
# REDIS_URL = "redis://localhost:6379"
# CELERY_RESULT_BACKEND = REDIS_URL + "/2"
# Beat: the enrichment work queue needs its reaper (expired leases, stalled work, consumer restart) every minute.
# Beat entries are named by app prefix: "enrichment.reap" belongs to django_enrichment.
# CELERY_BEAT_SCHEDULE = {"enrichment-reap": {"task": "enrichment.reap", "schedule": 60}}
# django_stock_alerts: the restock check every 5 minutes and the daily retention, both on the stock_alerts queue.
# from celery.schedules import crontab
# CELERY_BEAT_SCHEDULE["stock-alerts-check"] = {"task": "django_stock_alerts.check", "schedule": 300}
# CELERY_BEAT_SCHEDULE["stock-alerts-retention"] = {
#     "task": "django_stock_alerts.retention", "schedule": crontab(hour=3, minute=30)
# }
# django_leads: drafts that met the daily quota go on at the first hour of the next working day; without it they wait
# for good. The retention task runs daily and picks the channel's cadence (quarterly by default) itself.
# CELERY_BEAT_SCHEDULE["leads-draft-waiting"] = {"task": "django_leads.draft_waiting", "schedule": crontab(minute=1)}
# CELERY_BEAT_SCHEDULE["leads-anonymise-inactive"] = {
#     "task": "django_leads.anonymise_inactive", "schedule": crontab(hour=4, minute=0)
# }

# django_stock_alerts: storefront links of the alert emails, per channel idx. A channel without a product link accepts
# no back-in-stock requests (the public API answers 404 there).
# STOCK_ALERTS_PRODUCT_URL = {"default-europe": "https://shop.example.com/{country}/product/{url_key}?variant={sku}"}
# STOCK_ALERTS_CANCEL_URL = {"default-europe": "https://shop.example.com/{country}/stock-alert/cancel?token={token}"}

# QMS quantities strategy per environment: "XRAY" (CSV/point-in-time driven, used by the
# Emporium demo package) or "ZULU" (storage-driven). Default in django_qms is ZULU.
# QMS_TYPE = "XRAY"

# CORS — browser frontends (storefront demo, admin CMS) call the API cross-origin.
# Dev harness may allow all; production lists explicit origins.
# CORS_ALLOW_ALL_ORIGINS = True
# CORS_ALLOWED_ORIGINS = ["https://shop.example.com"]
