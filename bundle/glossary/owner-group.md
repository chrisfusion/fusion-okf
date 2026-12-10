---
type: Glossary Term
title: Owner group
description: Team that owns platform resources; resolved by the BFF at login and forwarded as X-User-Groups, not enforced by any service yet.
tags: [glossary, bff, shared, multi-tenancy]
x-fusion-release: "1.0"
status: draft
generated: { by: claude-code/opus-5.5, at: 2026-12-10T12:15:45Z }
sources:
  - { id: bff, resource: repo://fusion-bff/CLAUDE.md, title: fusion-bff CLAUDE.md }
  - { id: mt, resource: repo://fusion-shared/docs/multi-tenancy.md, title: Multi-tenancy / Ownership plan }
---

Separate from role-based RBAC. Membership = mapped OIDC group ∪ direct match on email or user id. Stored in the BFF tables `owner_groups`, `owner_group_oidc_mappings`, `owner_group_members`; resolved at login and forwarded upstream as `X-User-Groups`.[^bff]

**Today:** forward-only, nothing is enforced by owner group; a shared default group (`DEFAULT_OWNER_GROUP`) is always added.

Planned: personal groups, read and write scope and enforcement in every service - see the [multi-tenancy initiative](/plans/multi-tenancy/initiative.md). Do not extend the default-group code; [personal groups and the wildcard mapping](/plans/multi-tenancy/changes/fusion-bff.md) replace it.[^mt]

See [trusted headers](/contracts/trusted-headers.md), [fusion-shared](/services/fusion-shared.md).

[^bff]: fusion-bff CLAUDE.md
[^mt]: Multi-tenancy / Ownership plan
