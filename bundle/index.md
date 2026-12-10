---
okf_version: '0.3'
title: fusion-platform knowledge bundle
description: Cross-repository knowledge about the fusion platform - release 1.0 as it is on main (services, contracts, CRDs, APIs, conventions, operations, known issues) and plans/ for release 2.0. Every page names its release in x-fusion-release.
license: GPL-3.0-or-later
---

# fusion-platform knowledge bundle

Every page names its release in `x-fusion-release`, shown in each listing as `1.0` or `2.0`.
Every directory except `plans/` describes the platform as it is: today that is release 1.0 on main, checked against the repositories. Once 2.0 features are implemented, their pages are marked `2.0` and sit next to the 1.0 pages.
[plans](plans/index.md) holds intended changes - mostly for [Platform 2.0 (Citadel)](plans/platform-2.0/initiative.md). A plan page is never a statement about the current system. For 2.0 work this bundle wins over the CLAUDE.md files.

## Subdirectories

* [apis](apis/index.md) - One page per service API - base path, auth, route groups and gotchas, linking to the OpenAPI file or router instead of copying it.
* [contracts](contracts/index.md) - Shapes shared between services - manifests, naming, env vars, headers, labels.
* [conventions](conventions/index.md) - Rules every repo follows - offline builds, logging, changelog and releases, Helm and CRDs, operators, health endpoints.
* [decisions](decisions/index.md) - Implemented architecture decisions with context and consequences. Decisions that are not implemented yet live in their initiative under plans/.
* [glossary](glossary/index.md) - Platform terms, one page per term.
* [issues](issues/index.md) - Verified bugs, inconsistencies and stale documentation across repos, each with cause, impact and fix.
* [operations](operations/index.md) - Running the platform locally - minikube, per-service deploys, Postgres, DNS, Gitea and Flux.
* [plans](plans/index.md) - Intended changes, not current facts - initiatives with their design, decisions, per-repo changes, milestones and tasks, plus single ideas.
* [platform](platform/index.md) - What the platform is, how the services fit together and the end-to-end artifact flow.
* [services](services/index.md) - One page per fusion-* repository - purpose, interfaces, dependencies, deployment.
