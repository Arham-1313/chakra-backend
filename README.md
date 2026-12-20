# Chakra backend

[![Licence: Apache-2.0](https://img.shields.io/badge/licence-Apache--2.0-blue.svg)](LICENSE)

The Django API behind Chakra, the content management system that runs [iitr.ac.in](https://iitr.ac.in): it stores every page as XML, publishes and previews pages through the transpiler, and serves the file manager and sign-in.
Built and maintained by IMG, IIT Roorkee. This repo is taking part in MergeFest 2026, IMG's contribution event: see [how to take part](CONTRIBUTING.md#taking-part-in-mergefest).

Chakra is five repos:

| Repo | What it is |
| --- | --- |
| [chakra-frontend](https://github.com/IMGIITRoorkee/chakra-frontend) | The editor (Next.js) where departments build and publish their pages |
| [chakra-backend](https://github.com/IMGIITRoorkee/chakra-backend) | This repo: the API (Django): page data, publishing, file manager, sign-in |
| [chakra-core](https://github.com/IMGIITRoorkee/chakra-core) | The transpiler (Scala) that turns a page's XML into static HTML |
| [chakra-library](https://github.com/IMGIITRoorkee/chakra-library) | The styles, scripts and header/footer fragments every page loads |
| [chakra-docker](https://github.com/IMGIITRoorkee/chakra-docker) | The Docker stack, and the setup guide for running all of Chakra locally |

**Set up:** to run the whole of Chakra on your laptop, follow the [setup guide in chakra-docker](https://github.com/IMGIITRoorkee/chakra-docker#readme). To work on the backend alone, see [Setup in CONTRIBUTING.md](CONTRIBUTING.md#setup).

**Contributing:** [CONTRIBUTING.md](CONTRIBUTING.md) explains how to register for MergeFest, claim an issue with `/claim`, and open a pull request. Report security problems privately as described in [SECURITY.md](SECURITY.md).

# Apps

- Auth (oauth and permission manager)
- Generator
- Filemanager
- ConfEditor

# Functionality

- JSON to XML
- XML to JSON
- Image upload
- Add metadata to page 
- Page Edit Log
- Dynamic Page (Data load option/ and publish)
- FileManager (for josh users)
- Oauth Based Login
- Give someone permision (different kinds)
- Josh User -> Publish website (Admin should be able to allocate subdomain)

- ConfEditor => short url, subdomain pipeline

# Folder Structure of Files Stored
- Main Folder
    - Josh users
    - IITR Website
        - All departments, schools, centres
            - For instance, CSE
                - page.html
                - assets
                    - img
        - Main
            - page.html
            - assets
                - img

## Development & Quality Checks

We enforce code quality standards on all pull requests. Before pushing your code, please run the following checks.

First, ensure you have the required tools installed:
```bash
cd codebase/chakra-backend
pip install -r requirements.txt
pip install ruff
```

We provide a `Makefile` to make running checks easy:

- `make format` - Auto-formats your code and fixes common lint issues.
- `make lint` - Checks for linting errors without modifying files.
- `make check` - Runs Django system compilation/configuration checks.
- `make test` - Runs backend unit tests.
- `make full-check` - Runs all of the above sequentially (recommended before opening a PR).

If you are not using `make`, you can run the raw commands:
- Lint: `ruff check .`
- Format: `ruff format .`
- Check: `python manage.py check`
- Test: `python manage.py test`

## Production Hardening Notes

- `SECRET_KEY` must be provided via environment variable and is required at startup.
- `debug_toolbar` is enabled only when `DEBUG=True`.
- Probe endpoints are available:
  - `GET /health/` for liveness (`200` when process is up).
  - `GET /ready/` for readiness (`200` when DB is reachable, `503` otherwise).

## CI/CD Workflow

This repository uses GitHub Actions (`Backend Quality Gate`) to automatically run linting, composition checks, and unit tests on every pull request.

If you are running this workflow in your own fork, you can optionally configure **GitHub Secrets** (`Settings > Secrets and variables > Actions`) to provide production-parity environment variables:
- `DB_PASS`, `SECRET_FLASK`, `SECRET_TOKEN`, `RABBITMQ_DEFAULT_PASS`, `EMAIL_HOST_PASSWORD`, `ELASTIC_PASS`

These secrets are used to validate that the application compiles and connects correctly with secure configurations. If not provided, the workflow uses safe fallback defaults for CI testing.

# Note

- Menu and Footer change seperate option. On updation all pages will be updated.
    - if a page is saved as Draft do not publish it
    -  maintain 2 xmls draft and published
- Each dept is itself a subdomain
- Short Urls (TBD)
- Maintain special files like header, footer change of which affects many.
- Changes to Omniport Chakra

# Later Goals
 - Search on iitr website
 - Add logging
