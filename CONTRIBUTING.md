# Contributing

The backend is the Django API behind the Chakra editor: it stores every page of iitr.ac.in as XML, runs publishing and previews, and serves the file manager and sign-in.
Department and centre web teams use it every day, so a bug here can stop a page from going live.
Chakra is built and maintained by IMG, IIT Roorkee, and this repo is taking part in MergeFest 2026, IMG's contribution event. If you're here for MergeFest, start with [Taking part in MergeFest](#taking-part-in-mergefest).

Chakra is five repos: the [editor](https://github.com/IMGIITRoorkee/chakra-frontend) (Next.js), the [backend](https://github.com/IMGIITRoorkee/chakra-backend) (Django) (this repo), the [transpiler](https://github.com/IMGIITRoorkee/chakra-core) (Scala) that builds pages from XML, the [component library](https://github.com/IMGIITRoorkee/chakra-library) (CSS and JavaScript every page loads), and the [Docker stack](https://github.com/IMGIITRoorkee/chakra-docker) that runs them together.

## Taking part in MergeFest

1. **Register** on <https://mergefest.channeli.in> with your GitHub username and your year. The bot only lets registered people claim issues, and it picks up new registrations within a few minutes.
2. **Pick an issue** labelled [easy](https://github.com/IMGIITRoorkee/chakra-backend/labels/easy), [medium](https://github.com/IMGIITRoorkee/chakra-backend/labels/medium) or [hard](https://github.com/IMGIITRoorkee/chakra-backend/labels/hard) that has no assignee. An issue can be claimed only if it has exactly one of these labels.
3. **Comment `/claim`** on it. The bot assigns it to you if the rules below allow it, or replies with the reason it can't. Comment `/unclaim` to give it back.
4. **Open a pull request** that closes it before the claim runs out. A draft pull request counts, so open one early.

| | Easy | Medium | Hard |
| --- | --- | --- | --- |
| Who can claim | 1st years | 1st and 2nd years | 1st and 2nd years |
| Points on merge | 15 | 30 | 60 |
| Most per person in this repo | 3 | 5 | no limit |
| Claim released if no pull request within | 1 day | 2 days | 4 days |

- You can hold at most 2 open issues in this repo and 4 across all MergeFest repos at once. A slot frees up when your pull request is merged, when you `/unclaim`, or when the claim runs out.
- Issues labelled [newcomer](https://github.com/IMGIITRoorkee/chakra-backend/labels/newcomer) are kept for first-timers: you can claim one only if you have no merged pull request in MergeFest yet and hold no other issue.
- Found a real problem? Open an issue. Once a maintainer labels it, you can claim it even at your limit, and it doesn't count toward the limits. The year rule still applies.
- Points go to the author of the merged pull request for each issue it closes that is assigned to them.

If an issue asks for a proposal, post your plan as a comment first and wait for a maintainer to agree.
The full rules are at <https://mergefest.channeli.in>.

## Setup

To run the whole editor, with the frontend, the transpiler, Postgres and the rest, follow the [setup guide in chakra-docker](https://github.com/IMGIITRoorkee/chakra-docker#readme). Use it for anything you want to click through.

For backend-only work, such as models, views and tests, you only need Python 3.12 and Postgres 15:

Fork [IMGIITRoorkee/chakra-backend](https://github.com/IMGIITRoorkee/chakra-backend) on GitHub, then clone your fork and add the original as `upstream`:

```sh
git clone https://github.com/<your-username>/chakra-backend.git
cd chakra-backend
git remote add upstream https://github.com/IMGIITRoorkee/chakra-backend.git
```

Then:

```sh
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# A throwaway Postgres for the tests
docker run -d --name chakra-pg -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=test_db -p 5432:5432 postgres:15

cp chakra_backend/stencil.env chakra_backend/.env
```

Fill in `chakra_backend/.env`: `DB_NAME=test_db`, `DB_USER=postgres`, `DB_PASS=postgres`, `DB_HOST=localhost`, `DB_PORT=5432`, any long random `SECRET_KEY`, `DEBUG=True`, and `http://localhost` for the URLs. The env block at the top of [`.github/workflows/backend-quality.yml`](.github/workflows/backend-quality.yml) is a complete working example with dummy values. Never commit `.env`, and never put a real password or token in an issue or pull request.

```sh
set -a; source chakra_backend/.env; set +a
python manage.py migrate
python manage.py test
```

## Checks

CI runs these on every pull request ([`backend-quality.yml`](.github/workflows/backend-quality.yml)). Run them before you push:

```sh
ruff check .                 # lint
ruff format --check .        # formatting; `ruff format .` fixes it
python manage.py check       # Django system checks
python manage.py test        # unit tests
git ls-files '*.py' '*.sh' | xargs python3 .github/scripts/comment_lint.py
```

`make full-check` runs the first four. CI also checks:

- **Coverage of your change:** at least 90% of the lines you add or change must be run by a test (`diff-cover`).
- **Copy-paste:** duplicated Python must not grow (`jscpd`).
- **Comments:** no commented-out code, no comment blocks over two lines, no issue numbers, no notes saying which tool wrote the code.

## Pull requests

- Fork the repo, and start each issue on a new branch from an up-to-date `staging`:

  ```sh
  git fetch upstream
  git switch -c <short-branch-name> upstream/staging
  ```

- Open the pull request from that branch in your fork against `staging`. One issue per pull request.
- The description must close the issue (`Closes #12`), and you must be assigned to it. The `Linked issue` check fails without it.
- The description must have a `## Summary` and a `## Test plan` section with real content. The `description` check fails if either is missing or empty. The [pull request template](.github/PULL_REQUEST_TEMPLATE.md) has both.
- The title says what the pull request does, e.g. "Show the page title in the preview tab". Leave out issue numbers and prefixes like `feat:`.
- Commit messages are one line in the imperative, saying what the commit does. Maintainers merge with a merge commit, so every commit in your branch ends up in `staging`: squash "fix typo" commits into the one they fix before asking for review.
- If it isn't finished yet, open it as a draft.
- Add or update tests when you change behaviour.
- Fill in every section of the pull request template, including the **Merge Danger** (can a revert undo it, and what could break) and the AI tools you used.

## Review

Every pull request needs two things before it can be merged:

- **CI passes.** Every check on the pull request must be green.
- **One approving review** from a maintainer. Maintainers are the IMG CMS team in [`.github/CODEOWNERS`](.github/CODEOWNERS), and they are asked to review automatically when you open the pull request.

Reviewers may ask for changes. Push new commits to the same branch instead of opening a new pull request, reply to every comment, and resolve a conversation only once you've dealt with it. A new push dismisses earlier approvals, so ask for a re-review when you're done.

## Ground rules

- Every model change needs a migration (`python manage.py makemigrations`), committed with the change. Say in **Merge Danger** that it's one-way.
- Don't change the request or response shape of an endpoint without checking where [chakra-frontend](https://github.com/IMGIITRoorkee/chakra-frontend) calls it, and say so in the pull request.
- Use fake data in tests and fixtures. Never real students' or faculty members' details.
- Don't touch the deploy workflow or server configuration; maintainers handle those.

## Reporting bugs and security issues

Open an issue with the bug report template: what you did, what you expected, what happened, and the commit you tested.

Don't open a public issue or pull request for a security problem, such as a way to see or change data you shouldn't. Report it privately as described in [SECURITY.md](SECURITY.md).

## Code of conduct

Be kind, especially to people opening their first pull request. See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## AI tools

You can use AI tools, but say which ones in the pull request, and be ready to explain every line of your code.
