"""Single source of truth for the deployed site origin.

All canonical / og:url / JSON-LD / robots / sitemap URLs must derive from here.
Change SITE_ORIGIN once; run `python build/sync_urls.py` and
`python build/gen_sitemap.py` before deploying.
"""

SITE_ORIGIN = "https://subnautica2-guide.com"

# Legacy origin, kept only for migration. Never used when generating new URLs.
LEGACY_ORIGIN = "https://sueryue.github.io/subnautica2-guide"
