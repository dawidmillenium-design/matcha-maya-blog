# coworking
improvement 220 HTML files so they do not classified as a "low-value-content-farm" cities - matach maya - global hub - HTML 

## Sitemap maintenance
After editing any of the 235 selected city planners or editorial pages, run `python generate_sitemap.py` and `python check_sitemap_quality.py` before committing. Include `sitemap.xml` and `.github/sitemap-page-fingerprints.json` in the same change. The versioned fingerprint ledger detects actual per-page HTML byte changes; only new or changed pages receive the current UTC timestamp. Unchanged pages preserve prior date/timestamp. The legacy `python make_sitemap.py` entry point invokes the same generator instead of sweeping archived HTML into the sitemap. The sitemap is a discovery hint, not an indexing guarantee.
