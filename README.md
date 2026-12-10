# fusion-okf

Cross-repository knowledge about the fusion platform, packaged as an
[Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format) (OKF v0.3) bundle:
plain markdown with YAML frontmatter, readable by humans and agents alike.

The per-repo `CLAUDE.md` files stay authoritative for repo-internal details (commands, code layout,
code-level gotchas). This bundle holds what spans repositories: how the services fit together, the
contracts between them, the CRDs, shared conventions and the glossary. It does not modify any other repo.

## Layout

```
bundle/            the OKF bundle (only concepts, index.md, log.md and .okf-dirs.yaml)
  platform/        overview and end-to-end artifact flow
  services/        one page per fusion-* repo
  contracts/       metadata.yaml, naming, env vars, headers, labels
    crds/          the eleven CRDs
  glossary/        one page per term
  apis/ conventions/ operations/ decisions/ issues/
  plans/           intended changes - NOT the current system
    ideas/         single ideas
    <initiative>/  initiative.md, design.md, decisions/, changes/, milestones/, tasks/
tools/okf_check.py validator, index generator, drift check
```

Everything outside `plans/` describes the platform as it is on main. `plans/` holds what is
intended; see [Planning a feature](#planning-a-feature).

## Releases: 1.0 and 2.0

Every page names its release in `x-fusion-release` (`"1.0"`, `"2.0"` or both as a list), and every
listing shows it, so it is always clear which world a page belongs to.

- **1.0** is the platform as it is today. The current-state pages describe it and are checked
  against the repos. The repos' CLAUDE.md files stay as they are for 1.0 work.
- **2.0**, named **Citadel**, is planned in `plans/` under [Platform 2.0](bundle/plans/platform-2.0/initiative.md). It
  builds on 1.0 and is implemented from this bundle; for 2.0 work the bundle wins over the
  CLAUDE.md files, which only hold Claude-related things.
- Once a 2.0 feature is implemented, its current-state page is marked `"2.0"` and sits next to the
  1.0 pages.

Start reading at [`bundle/index.md`](bundle/index.md) or [`bundle/platform/overview.md`](bundle/platform/overview.md).

## Profile (rules on top of OKF v0.3)

| Field | Rule |
|---|---|
| `type` | One of `Platform Overview`, `Service`, `Custom Resource`, `REST API`, `Contract`, `Convention`, `Playbook`, `Decision`, `Glossary Term`, `Known Issue` |
| `title`, `description` | Required (OKF only requires `type`); `description` is one sentence and feeds `index.md` |
| `tags` | Service short names (`forge`, `index`, `weave`, `bff`, `ext-bff`, `wizard`, `runner`, `content`, `spectra`, `fleet`, `shared`) plus topic |
| `resource` | The thing described, as `repo://<repo>/<path>` or an absolute URL |
| `sources` | Files the page was derived from, `repo://<repo>/<path>`; claims cite them with footnotes `[^id]` |
| `generated` | `{ by: claude-code/opus-5.5, at: ... }` for generated content, `human:<id>` for hand-written |
| `verified` | List of review events, appended by `make verify`. Under OKF v0.3 only an event at or after `generated.at` counts, so a content change needs a new review |
| `x-fusion-release` | Required on every page: `"1.0"`, `"2.0"` or a list of both (quoted) |
| `x-fusion-resolution` | Required on `Known Issue` pages, forbidden elsewhere: `unresolved`, `resolved` or `wontfix` (shown in the generated index) |
| `status` | Generated pages start as `draft`, become `stable` after review |
| Links | Bundle-absolute (`/services/fusion-forge.md`) |
| Timestamps | Date-time with offset (`Z`) or a date; `generated.at` changes only with a meaningful content change |
| Other keys | Own keys are extension keys named `x-fusion-<name>` |

`repo://<repo>/<path>` resolves against the directory that contains the sibling `fusion-*` clones
(by default the parent of this repo). It keeps paths stable and free of internal hostnames.

## Planning a feature

Plans live in the same bundle, so the graph shows which current pages a plan touches, but they
never mix with current facts:

1. **Small idea** - one page in `bundle/plans/ideas/` (`type: Idea`).
2. **Initiative** - a folder `bundle/plans/<name>/` with `initiative.md` (`type: Initiative`), then as
   needed `design.md`, `decisions/`, `changes/<repo>.md` (one per affected repo), `milestones/` and
   `tasks/` (prefix the file names, `m1-`, `t01-`, to keep the order).
3. **Canonical text** - the initiative or idea names it in `x-fusion-canonical`:
   - `okf`: the bundle is the master. Repo docs can be generated from it later.
   - `repo://<repo>/<path>`: a repo document is the master. The plan pages summarize it, and the
     URI must also be in `sources`, so `make drift` reports when that document changes.
4. **Current-state pages** mention a plan only as a link (`Planned: [x](/plans/...)`). The checker
   warns about planning words (*planned*, *proposal*, *proposed*) outside `plans/` in lines without
   such a link. Words inside backticks are ignored.
5. **Done** - set the lifecycle to `done`, update the current-state pages from the code (the drift
   check confirms them) and keep the plan as history. A decision moves to `decisions/` once it is
   implemented, leaving a `status: deprecated` page with `superseded_by` at the old path.

Plan fields (only allowed under `plans/`):

| Field | Rule |
|---|---|
| `type` | `Initiative`, `Design`, `Decision`, `Change`, `Milestone`, `Task` or `Idea` |
| `x-fusion-lifecycle` | Required: `idea`, `proposed`, `accepted`, `in-progress`, `done`, `rejected`, `superseded` |
| `x-fusion-canonical` | Required on `Initiative` and `Idea`: `okf` or a `repo://` URI listed in `sources` |
| `x-fusion-affects` | Current-state pages the plan changes |
| `x-fusion-resolves` | `Known Issue` pages it fixes |
| `x-fusion-depends-on` | Other plan pages |
| `x-fusion-milestone` | One `Milestone` page |
| `status` | Whether the page was reviewed: `verified` means the user agreed to the plan, not that it matches the code |

All relation values are bundle-absolute paths. OKF does not treat extension keys as graph edges,
so `make index` writes them into a generated **Relations** block at the end of each plan page.
Milestones also list their members. `plans/index.md` shows every plan with its progress, and every
current page with the plans that affect it.

Template for a task:

```markdown
---
type: Task
title: Adopt ownership in fusion-index
description: One sentence - it feeds the index.
tags: [multi-tenancy, task]
x-fusion-release: "2.0"
x-fusion-lifecycle: proposed
x-fusion-milestone: /plans/multi-tenancy/milestones/m3-service-adoption.md
x-fusion-affects: [/services/fusion-index.md]
x-fusion-depends-on: [/plans/multi-tenancy/tasks/t01-shared-v0-1-0.md]
status: draft
generated: { by: human:chrisfusion, at: 2026-12-10T12:00:00Z }
---

What has to happen and why. Then `make index && make check`.
```

## Tooling

All checks run in Docker (Python 3.12); the sibling repos are mounted read-only.

```bash
make check      # validate + index.md up to date + drift (non-zero exit on errors)
make index      # regenerate every index.md from frontmatter
make drift      # pages whose repo:// sources changed after their generated.at
make validate   # conformance only
make verify PAGES="platform/overview.md"   # after human review: append a verified event, status stable
make viz        # graph viewer -> site/viz.html (official OKF reference agent, cloned to .okf-upstream/)
```

- **validate** - OKF conformance (frontmatter, `type`, reserved files) plus the profile above;
  footnotes must match a `sources[].id`. Broken links and missing local sources are warnings
  (OKF allows not-yet-written knowledge).
- **drift** - compares the last git commit of every `repo://` source with the page's
  `generated.at`. A newer source (or uncommitted changes) means the page may be stale: re-check it,
  update it and bump `generated.at`.
  Commits whose message contains `[okf-skip]` are ignored (use it for changes that cannot affect the
  bundle, such as the pointer line in each CLAUDE.md).
- **index** - `index.md` files and the Relations block of plan pages are generated; never edit
  them by hand. Directory headings, descriptions and intros come from `bundle/.okf-dirs.yaml`
  (`*/<name>` entries apply to every directory with that name).

## Contributing

1. Edit or add a concept under `bundle/`, keep the profile above.
2. `make index && make check`.
3. Add an entry to `bundle/log.md`.

## License

GPL-3.0 - see [LICENSE](LICENSE).
