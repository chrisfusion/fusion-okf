---
type: Decision
title: OpenFGA behind a fusion proxy service as the source of truth
description: Multi-tenancy gets a new OpenFGA-based library and a proxy service in front of OpenFGA that holds rights, memberships and ownership; the ownership package is deprecated.
tags: [multi-tenancy, openfga, permissions, shared, bff, decision]
x-fusion-release: "2.0"
x-fusion-lifecycle: accepted
x-fusion-affects: [/services/fusion-shared.md, /services/fusion-bff.md]
status: draft
generated: { by: human:chrisfusion, at: 2026-12-10T23:59:50Z }
sources:
  - { id: mt, resource: repo://fusion-shared/docs/multi-tenancy.md, title: multi-tenancy plan }
  - { id: shared, resource: repo://fusion-shared/CHANGELOG.md, title: fusion-shared CHANGELOG }
---

Follows from the [permissions idea](/plans/ideas/permissions.md). Part of the [multi-tenancy initiative](/plans/multi-tenancy/initiative.md). Each point is checked against the original plan: ✅ matches, ⚠️ changes, ➕ new.

# Decisions

## New library, `ownership` deprecated

Multi-tenancy needs a lot of rewriting anyway, so it gets a brand-new library based on OpenFGA, instead of reworking `ownership`. The library can live in fusion-shared. Its name is still open. The `ownership` package (v0.1.0)[^shared] is deprecated.

- ✅ W21: fusion-shared holds shared libraries, one package per library in one Go module.
- ⚠️ W21: `ownership` is no longer the first library.
- ⚠️ W16: enforcement stays in each service, but goes through the new library and OpenFGA.
- ⚠️ Milestone M1: its result (`ownership` v0.1.0) is deprecated.

## OpenFGA is the source of truth

OpenFGA is the source of truth for:

- rights: who may do what on an owner group or a single resource
- group membership: who is in which owner group
- resource ownership: which owner group a resource belongs to

Checked against the original plan:[^mt]

- ✅ W1: every resource still has exactly one owner group.
- ⚠️ W16: the BFF no longer resolves groups from its own tables.
- ⚠️ W19, W26, 4.3: the BFF tables (`owner_groups`, `owner_group_members`, OIDC mappings) are no longer the source of membership.
- ⚠️ W39: the `owner_group` column or label in a service is only a copy.

## Mappings

Users should work with OIDC, but it can't be assumed that they have access to their Keycloak. So users must be matchable through mappings.

- ✅ W25, W30, W33: mappings key on claim values, because the IdP can't be changed.

## A proxy service in front of OpenFGA

- **The service:** a dedicated service sits in front of OpenFGA, which is a server itself. It probably lives in its own git repo, alongside the BFF and weave, and is run, secured and logged like any other fusion service.
- **Everything goes through it:** writes (mappings, memberships, ownership) and checks alike. Services never talk to OpenFGA directly, so OpenFGA stays encapsulated.
- **Login:** the BFF calls the service at login.
- **Create and move:** services write resource ownership through the service.

Checked against the original plan:

- ✅ W16: the BFF stays the entry point at login.
- ⚠️ W8, W19, 4.3: the BFF no longer creates the personal group and resolves memberships in its own database. The service does.
- ⚠️ W15, 4.5: the move endpoint stays in each service, but the owner change goes through the service.
- ⚠️ W25-W29: the mapping admin is planned in the BFF (see open issue 8).
- ⚠️ 4.4: the new library is mainly the client of this service, not a decision engine.
- ➕ A new service and repo.

## Caching and list filtering

- **Caching:** a major reason for the proxy is that it can cache. It caches each user's owner groups and their direct grants on single resources. Every write goes through the proxy, so it invalidates exactly the affected entries.
- **List filtering:** a service gets the user's groups and grants from the proxy and filters its own query before pagination: `owner_group = ANY(groups) OR id = ANY(grants)`. For CRDs, the equivalent is a label selector plus the granted names. The service keeps `owner_group` as a copy, which is updated on every move.
- Single checks are not cached. Each one goes to OpenFGA.

Checked against the original plan:

- ✅ W17: the scope is pushed into the storage query before pagination, with the in-memory fallback for selectors that get too long.
- ✅ W39: the `owner_group` column or label stays, as a copy.
- ⚠️ W34: the BFF's group cache (60-second TTL) is replaced by the proxy cache, which invalidates on writes.
- W34, W35: the load targets apply to the path through the proxy.

## The proxy service: fusion-authorization

- **Name:** `fusion-authorization`.
- **Role:** the platform's authorization service. It does RBAC (rights through roles on owner groups), plus ownership and rights on single resources. It replaces the BFF's RBAC.
- **Language:** Go.
- **Deployment:** by fusion-fleet.
- **Repo:** in the Citadel [GitHub organisation](/plans/platform-2.0/initiative.md#github-organisation).

Checked against 1.0 and the original plan:

- ⚠️ 1.0: the BFF holds the global roles (RBAC) today. They move to fusion-authorization.
- ⚠️ W5, W24: global roles and rw/ro per group are replaced, as the [permissions idea](/plans/ideas/permissions.md) already says.
- ➕ The original plan has no such service.

## Mapping admin

fusion-authorization owns the mapping admin: OIDC group mappings, the seen OIDC groups, the combined overview, editing with search, filter and pagination, and the dry run. The BFF only passes the admin GUI's calls through.

Checked against the original plan:

- ⚠️ W25-W29: the endpoints move from the BFF to fusion-authorization. What they do stays.
- ⚠️ W26: the seen OIDC groups, with their data protection rules, are recorded by fusion-authorization.

## Personal groups

The personal-group rules of the original plan stay as they are, but fusion-authorization carries them out instead of the BFF: creation on first login, the configurable OIDC field, the collision rule, the name rules and the lifecycle.

Checked against the original plan:

- ✅ W8-W11, W19: the rules stay.
- ⚠️ W8, W19: fusion-authorization creates and keeps the personal group, not the BFF.

## Technical users and internal calls

- **Inside the namespace:** Kubernetes service accounts are used, for example by a customer module. A pod that may run in the Citadel namespace and has the service account may use internal services.
- **Service to service:** a call from one Citadel service to another is always authenticated, but not always authorized beyond the Kubernetes service account.
- **Technical users** are not Kubernetes service accounts. They are users, such as scripts or CI pipelines, that authenticate with an app key and use Citadel from outside over the API.
- A technical user has exactly one fixed owner group.
- A technical user's responsible human is only used for logging.
- They can work in exactly one context, see [contexts](/plans/multi-tenancy/decisions/contexts.md).
- Technical users come in through the [new BFF for external systems](/plans/platform-2.0/initiative.md#new-bff-for-external-systems).

Checked against the original plan:

- ✅ W37: external callers authenticate with an API key, through a BFF for external systems.
- ⚠️ W37: a technical user has one fixed owner group instead of read and write group lists.
- ⚠️ W18: internal service accounts no longer get configured group lists. Internal calls are authenticated, and authorized only where needed.
- ✅ [Permissions idea](/plans/ideas/permissions.md): technical users belong to exactly one fixed owner group; this now clearly means external technical users.

When an internal call needs authorization, following the original plan:

- A call from one Citadel service to another **for a user** (wizard to weave, weave to index) is checked for that user. The caller forwards only the user ID ([identity headers](#identity-headers)).
- Job pods may only ask for the run's owner group, for example when they download artifacts from index.
- Other internal calls only need authentication through the Kubernetes service account.

Checked:

- ✅ W22, W23: the target service checks the user the call is made for.
- ✅ W36: job pods are limited to the run's owner group.

## AI users

An AI tool such as opencode acts for a human: the human logs in, and the AI tool works with the human's identity but with restricted rights.

Checked against the original plan and the permissions idea:

- ⚠️ W37: opencode is no longer an external system with its own API key and configured groups.
- ✅ [Permissions idea](/plans/ideas/permissions.md): AI use is bound to the human, and its rights can differ from the human's.
- ⚠️ Permissions idea: it also says AI users belong to exactly one fixed owner group. Acting with the human's identity does not say that; open in the [contexts decision](/plans/multi-tenancy/decisions/contexts.md).

## Access overview

fusion-authorization answers "who can use this resource?" and "what belongs to this group?" with OpenFGA's own queries.

- ⚠️ W19, W27: the overview and the list of a group's resources come from fusion-authorization instead of BFF tables.

## Open source

- The OpenFGA client library is public, in fusion-shared.
- The OpenFGA model does not have to be private. Citadel is open source, and the model holds nothing specific to a real deployment.

## Direct changes with kubectl

An admission webhook asks fusion-authorization before Kubernetes accepts a create or change of a Citadel CR. So a CR created directly with `kubectl` goes through the same check as one created through an API.

Checked against the original plan:

- ⚠️ W22: the kubectl bypass was accepted as a limit (a Kubernetes RBAC concern). Now it is blocked.
- ✅ W20: fail closed also applies here; if fusion-authorization can't answer, the change is refused.
- The internal services that write CRs also pass the webhook; how they are treated depends on issue 17.

## Identity headers

- The BFF forwards only who the user is (`X-User-ID`), no groups.
- Each service asks fusion-authorization for the user's groups and grants.
- When a create names no owner group, the service asks fusion-authorization for the user's default group.
- Weave and wizard, when they call other services for a user, forward only the user ID.

Checked against the original plan:

- ⚠️ Design header contract: `X-User-Groups`, `X-User-Writable-Groups`, `X-User-All-Groups` and `X-User-Default-Group` are no longer sent (W13, W14, W24).
- ⚠️ Q25: the cap of 100 groups per header is gone.
- ⚠️ W14: the default group comes from fusion-authorization instead of a header. The rule itself stays.
- ⚠️ W18, W22: weave and wizard still forward the caller, but only the user ID.
- ✅ W16: the BFF stays the entry point.

## Running OpenFGA

- **Deployment:** fusion-fleet deploys OpenFGA, like every other fusion service.
- **Database:** OpenFGA gets its own database on the shared Postgres server.
- **Storage:** Postgres. It is OpenFGA's most mature storage, and fusion already runs Postgres, so no new database system is needed. MySQL would add a second system, SQLite can't serve several replicas, and in-memory loses everything on restart.
- **Image and chart:** the official OpenFGA image and Helm chart are used as they are. They are imported and shipped with Citadel; the [offline vendoring](/conventions/offline-vendoring.md) rule applies to our own code.
- **Dev data:** the dev Postgres keeps its data in emptyDir, so a pod restart wipes rights, memberships and ownership. index has the same limit and covers it with backup and restore.

Checked against the original plan:

- ➕ The original plan has no OpenFGA, so it says nothing about running it.

## Availability

- **Fail closed:** when access can't be checked, the answer is no.
- **Active and shadow:** fusion-authorization and OpenFGA each run as one active system plus a shadow system. When the active system fails for whatever reason, the shadow takes over. The replicas are there for availability, not for load balancing.
- **Cache:** only the active fusion-authorization serves requests, so only one cache is live and no invalidation has to reach other replicas. After a takeover the shadow starts with an empty cache; the first requests are slower until it fills, which is fine.

Checked against the original plan:

- ✅ W20: fail closed.
- ➕ The original plan has no failover, because it has no separate authorization service.

## Creating a resource

A create writes twice: the resource into the service's own store, then its ownership through fusion-authorization into OpenFGA. If the ownership write fails, the service deletes the resource again and the caller gets an error. No resource is left without an owner.

Checked against the original plan:

- ✅ W1: a resource never exists without an owner group.

# Open issues

*Infrastructure*

1. **Running OpenFGA:** decided, see [Running OpenFGA](#running-openfga).
2. **The proxy service:** decided, see [fusion-authorization](#the-proxy-service-fusion-authorization).
3. **Availability:** decided, see [Availability](#availability).
4. **Several proxy replicas:** answered by [Availability](#availability): one active cache, the shadow starts cold.

*Consistency*

5. **Two writes on create:** decided, see [Creating a resource](#creating-a-resource).
6. **Migration:** decided, see [Namespace and migration](/plans/platform-2.0/initiative.md#namespace-and-migration) in Platform 2.0: selected resources are copied into Citadel with a new owner, so there is no backfill.

*Contract*

7. **Headers and trusted proxies:** decided, see [Identity headers](#identity-headers).
8. **Mapping admin:** decided, see [Mapping admin](#mapping-admin).
9. **Personal groups:** decided, see [Personal groups](#personal-groups).

*From the permissions idea*

10. **Technical and AI users in exactly one fixed owner group:** decided for technical users, see [Technical users and internal calls](#technical-users-and-internal-calls) and [contexts](/plans/multi-tenancy/decisions/contexts.md). AI users are issue 11.
11. **AI users bound to a human:** decided, see [AI users](#ai-users) and [contexts](/plans/multi-tenancy/decisions/contexts.md). The owner-group question moved to the contexts decision.

*Other*

12. **Access overview:** decided, see [Access overview](#access-overview).
13. **Public repo:** decided, see [Open source](#open-source).
14. **Recording who created or changed a resource:** decided, see the [audit service](/plans/platform-2.0/initiative.md#audit-service) in Platform 2.0.
15. **kubectl bypass:** decided, see [Direct changes with kubectl](#direct-changes-with-kubectl).
16. **Postgres availability:** decided, see [Third-party tools and high availability](/plans/platform-2.0/initiative.md#third-party-tools-and-high-availability) in Platform 2.0: the user's concern.
17. **Internal authorization:** decided, see [Technical users and internal calls](#technical-users-and-internal-calls).

[^mt]: multi-tenancy plan
[^shared]: fusion-shared CHANGELOG

<!-- okf:relations - generated by 'make index' from the x-fusion-* frontmatter, do not edit -->
## Relations

* **Affects:** [fusion-shared](/services/fusion-shared.md), [fusion-bff](/services/fusion-bff.md)
<!-- /okf:relations -->
