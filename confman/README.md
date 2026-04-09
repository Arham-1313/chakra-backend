# CMS ConfMan

This directory houses code for the reverse proxy configuration manager of CMS3.0

### Tasks
- Maintain sub-domain configurations
    - Workflow includes a `conf_admin`, who should approve the sub-domain update request (by `Node Admin` or `Josh User`) (API endpoint + Email notification - To `conf_admin`)
    - On approval, the sub-domain should be updated and the configuration files must be re-created (Email notification - To `admin`, `conf_admin`, Request creator (`Node Admin` / `Josh User`))
- Maintain short-URL configurations
    - Short URLs are generated for specific pages when they are created
        - Index page of departments
        - Faculty pages
    - Admin should have an option to generate short urls for custom pages and update custom urls of all pages
- Maintain Global Reverse Proxy Configurations
- Generate configuration files for the reverse proxy server employed for serving the website
    - Generate 2 configurations
        - NGINX 
        - Apache2

### Note
- `confman/config.py` is still supported for local or deployment-specific overrides, but it is intentionally not tracked in git.
- If `confman/config.py` is absent, the app now falls back to `confman/config_defaults.py`, which provides project-local defaults and supports `CONFMAN_*` environment variable overrides.
- The legacy setup stencil lives at `config_stencil.py`.
