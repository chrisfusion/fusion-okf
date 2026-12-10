---
type: Initiative
title: Platform 2.0 (Citadel)
description: Umbrella for the next platform version, 2.0, named Citadel - built on 1.0, rethinks many decisions, with multi-tenancy as a big part; implemented from this bundle, not from the CLAUDE.md files.
tags: [platform, release, multi-tenancy]
x-fusion-release: "2.0"
x-fusion-lifecycle: proposed
x-fusion-canonical: okf
status: draft
generated: { by: human:chrisfusion, at: 2026-12-10T23:59:50Z }
---

Version 2.0 is named **Citadel**. Both names mean the same release; `x-fusion-release` uses `"2.0"`.

# Two worlds

- **1.0 (today):** the platform as it is on main. It stays as it is. The CLAUDE.md files in the repos keep working, including their pointers to the multi-tenancy plan in fusion-shared, to avoid too big a gap during current work. In this bundle, the current-state pages describe 1.0 (`x-fusion-release: "1.0"`) and are checked against the repos.
- **2.0 (planned):** this bundle plans version 2.0. 2.0 builds on 1.0, but many decisions get rethought.

Every page in the bundle names its release in `x-fusion-release`, so it's always clear which world a page belongs to.

# Rules for 2.0

- **okf is the knowledge base:** 2.0 is implemented from this bundle. For 2.0 work, the bundle wins over the CLAUDE.md files.
- **CLAUDE.md files** only hold Claude-related things.
- **New current-state pages:** once 2.0 features are implemented, their current-state pages are marked `"2.0"` and sit next to the 1.0 pages.

# Namespace and migration

- **Own namespace:** Citadel runs in a completely new namespace, next to 1.0.
- **Migration by copy:** an old resource is read and created again as a new resource in Citadel. Only some resources are migrated, not all.
- **New owner:** each copy gets a new owner when it is created, through the normal create path, including the ownership write through [fusion-authorization](/plans/multi-tenancy/decisions/openfga-proxy.md#the-proxy-service-fusion-authorization).
- **Throttled:** the migration can be throttled, so the number of writes is no problem.
- **Checks from day one:** access checks are on from the start; there is no switch.
- **Who decides:** an admin decides what is migrated. Scripts are provided for some users and instances.
- **Everyone else starts fresh:** all other customers start from scratch. They get templates generated from their old resources, for example a tool that takes old chains and converts them into Citadel chains.

Checked against the original multi-tenancy plan:

- ⚠️ W20: replaced. No in-place migration, no legacy group, no enforcement switch per service.
- ⚠️ W34: in-place migration batching is not needed.
- ✅ W35: the migration load is no longer a concern.

# New BFF for external systems

Citadel gets a new BFF for external systems. It replaces fusion-ext-system-bff, which is old. Technical users (scripts, CI pipelines with an app key) come in through it, see [technical users](/plans/multi-tenancy/decisions/openfga-proxy.md#technical-users-and-internal-calls). Its name is still open.

- ⚠️ 1.0 and W37: fusion-ext-system-bff is replaced.

# Opencode BFF

Citadel gets a separate BFF for opencode, with MCP. It allows only AI [contexts](/plans/multi-tenancy/decisions/contexts.md). So Citadel has three BFFs: web, external systems, and opencode.

- ⚠️ W37: opencode no longer goes through the BFF for external systems.

# Audit service

- Citadel gets a dedicated audit service that stores audit logs: who created or changed a resource.
- It is unknown which audit tool a customer uses (ELK, another log tool or an audit tool), so the service works as a proxy that sinks the logs to a configured target.
- An audit entry also records the [context](/plans/multi-tenancy/decisions/contexts.md) and the responsible person.
- Its name is still open. It might also handle [versioning](/plans/ideas/versioning.md); that is only an idea.

Checked against the original multi-tenancy plan:

- ⚠️ Audit was only structured logging (slog) in each service; now there is a central service.
- ✅ [Permissions idea](/plans/ideas/permissions.md): it is recorded who created or changed a resource.
- ➕ Neither the original plan nor 1.0 has an audit service.

# Third-party tools and high availability

- **Principle:** Citadel concentrates on its own concerns, not on third-party tools.
- High availability of the database is the user's concern.
- The full deployment ships a simple Postgres without high availability.
- Users who want high availability provide and run their own database.

Checked:

- ✅ 1.0: fusion-index already uses an external Postgres and dropped the bundled chart ([decision](/decisions/index-external-postgres-distroless.md)).
- ✅ [Availability](/plans/multi-tenancy/decisions/openfga-proxy.md#availability): Citadel's own services, such as fusion-authorization, still run with a shadow.

# GitHub organisation

- Citadel gets its own GitHub organisation, on the free plan. Its name is still open.
- 1.0 stays under `chrisfusion`.
- New Citadel repos, such as [fusion-authorization](/plans/multi-tenancy/decisions/openfga-proxy.md#the-proxy-service-fusion-authorization), go into the organisation.
- A repo that carries on into 2.0 is copied into the organisation as a new repo; the 1.0 repo stays where it is.

# Parts

- [Multi-tenancy](/plans/multi-tenancy/initiative.md) - a big part of 2.0
- [Permissions and rights](/plans/ideas/permissions.md)
- [Customer secrets](/plans/ideas/customer-secrets.md)
- [Resource management](/plans/ideas/resource-management.md)

# Open issues

1. **GitHub organisation:** decided, see [GitHub organisation](#github-organisation). Still open: its name.
