# Roadmap: reaching v1.0.0

skillgrowth is currently `0.x` — under [SemVer](https://semver.org/),
that means "anything may still change," and this project has used it
that way: most releases have been additive feature drops. Early ones
were cut as patch bumps regardless of size; since 0.5.0 the
patch-vs-minor rule in `CLAUDE.md`'s "Versioning and releases" decides
the digit.

`v1.0.0` is a deliberate milestone, not something that falls out
automatically from a version-bump rule. It marks the point where the
core feature set is considered done, and upgrading an existing
self-hosted install is treated as a real compatibility commitment
rather than "probably fine, hasn't broken yet."

## Checklist

- [x] **Core loop is feature-complete.** The pages that make up the
  Concept page's five-step loop (Vision → track skills/activity →
  record education/work/projects → reflect against Vision → prepare for
  the next career move — Dashboard, Vision, Self Feedback, Profile,
  Skills, Activity, Certifications, Portfolio, Skill Network, Export,
  AI Career Support)
  are all in place, and recent releases have stopped adding *new
  pages/nav items* — only refinements to what's already there.
  Verified 2026-12-27: the last new page/nav item was Bookmarks in
  0.5.0 (2026-10-05); across the six releases since (0.5.1 through
  0.8.0), `frontend/src/router` has no added or removed route and the
  sidebar menu in `frontend/src/App.vue` has no added or removed item —
  they refined existing pages, added backend capabilities (MCP server,
  extensions, offline queue) and fixed bugs.
- [x] **Self-hosting operational basics are in place.** Health check
  (`GET /api/health`, done), an optional access gate for internet-facing
  instances (`SKILLGROWTH_BASIC_AUTH_*`, done), PWA installability
  (done) — the baseline for "I can run this on my own server and
  trust it to behave." Verified 2026-10-04: all three present in
  `app/main.py`, `app/basic_auth.py`, and `frontend/vite.config.js`'s
  `VitePWA` setup. Re-checked 2026-12-27: unchanged, and the Docker
  image now also runs as a non-root user.
- [x] **Schema migrations stay additive-only.** `app/db.py`'s
  `_ensure_column`/`_ensure_index` approach (see
  `docs/ARCHITECTURE.md`'s "Schema changes with no migration tool") has
  never required a destructive change so far — 1.0 is where this
  becomes an explicit promise for existing installs' upgrade path, not
  just incidental practice. Verified 2026-10-04: every call in
  `app/db.py` adds a column/index; `CHANGELOG.md` has no `ALTER`/`DROP`
  or other destructive schema entry in its history. Re-checked
  2026-12-27: still true through 0.8.0 (the only `DELETE` in `app/db.py`
  clears the derived `search_index` table before rebuilding it).
- [ ] **Docs match reality.** `README.md`, `docs/FEATURES.md` /
  `FEATURES.ja.md`, `docs/ARCHITECTURE.md`, `docs/CONTRIBUTING.md`, and
  `SECURITY.md` accurately describe what's actually implemented, with
  no stale sections left over from removed/changed features.
  **Partially audited 2026-10-04**: cross-checked all five files
  against `app/routers/`, `app/models.py`, `frontend/src/router`, and
  `Makefile`; found and fixed two drifts (README's stale "no resume/CV
  parsing" claim, and a missing rirekisho mention in the backup
  description — see `CHANGELOG.md`). 
  **Re-audited 2026-12-27** (also covering `README.ja.md`):
  - Every concrete reference in those files was checked mechanically
    against the code: 66 `METHOD /path` endpoints against `/openapi.json`,
    116 file paths, 23 `file::symbol` references, 63 `Model.field`
    references, 40 environment variables and 8 `make` targets — none
    broken (detectors confirmed with a deliberately broken test document).
  - Reverse check: the 79 OpenAPI endpoints no doc names explicitly are
    the CRUD behind features `FEATURES.md`/`FEATURES.ja.md` do describe;
    `ARCHITECTURE.md` now points to `/docs` as the full reference.
  - Every backend change since the previous audit (0.5.0 → 0.8.0) has a
    matching `ARCHITECTURE.md` section, and every user-facing one appears
    in both `FEATURES` files.
  - The six README screenshots were retaken from 0.8.x with the sample
    data; two UI strings that had drifted (Resume Import not mentioning
    PDF, the Word template hint saying the Markdown card is "above") were
    fixed.

  Still unchecked because of the one known stale asset left:
  `docs/images/demo-quick-update.gif` was recorded on 0.7.3 and still
  shows the old "AI Integration" link label and no Getting started card.
  Everything else is done: on 2026-12-27 `ARCHITECTURE.md` was also
  read line by line against the code (every field of its ER diagram
  checked against `app/models.py`, every table now on it), and the 11
  drifts found were fixed — see `CHANGELOG.md`.
- [x] **CI is consistently green.** `make check` passes on `main`, and
  dependency updates (Dependabot) are being kept current rather than
  piling up. Verified 2026-10-04: latest CI run on `main` is green, zero
  open PRs (`gh pr list`), and the last 10 Dependabot PRs were all
  merged same-day or within days of opening. Re-checked 2026-12-27:
  the last 10 CI runs on `main` are green and the six open Dependabot
  PRs were merged the same day (zero open PRs again).

## Not a hard requirement, but worth weighing

- **External usage signal** — someone other than the maintainer running
  it, filing an issue, opening a PR, or the project appearing somewhere
  like awesome-selfhosted (tracked separately as OpenProject milestones
  `#895`/`#896`). This is a traction signal, not a technical readiness
  one — a project can be technically 1.0-ready with zero outside users,
  and this project's `v1.0.0` decision doesn't have to wait on it. It's
  listed here because it's a common informal bar other maintainers use
  before calling something 1.0, not because this project requires it.
  As of 2026-12-27: no outside issues or PRs yet, 0 stars, 1 fork.

## What v1.0.0 changes going forward

Once cut, the major digit becomes the real breaking-change gate:
`### Added` entries keep landing as minor releases per `CLAUDE.md`'s
rule, but anything that would break an existing install on upgrade — a
destructive schema change, a backup/restore format break, removing a
working feature or endpoint without a replacement, a Docker/env
requirement that breaks existing deployments — bumps the major version
instead, called out prominently in that release's notes.
