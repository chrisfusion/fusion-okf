---
type: Decision
title: Contexts decide what a user may do
description: A user can work in several contexts (admin, normal, AI); the entry point and the way of authentication decide which contexts are possible, and technical users are bound to exactly one.
tags: [multi-tenancy, permissions, auth, decision]
x-fusion-release: "2.0"
x-fusion-lifecycle: accepted
status: draft
generated: { by: human:chrisfusion, at: 2026-12-10T23:59:59Z }
sources:
  - { id: mt, resource: repo://fusion-shared/docs/multi-tenancy.md, title: multi-tenancy plan }
---

Part of the [multi-tenancy initiative](/plans/multi-tenancy/initiative.md). Refines [technical users](/plans/multi-tenancy/decisions/openfga-proxy.md#technical-users-and-internal-calls) and [AI users](/plans/multi-tenancy/decisions/openfga-proxy.md#ai-users) in the OpenFGA decision. Each point is checked against the original plan:[^mt] ✅ matches, ⚠️ changes, ➕ new.

# Decisions

## Ways of authentication

- Human users log in with OIDC.
- Technical users use an API key or an access token.
- Every access has a responsible person.

Checked:

- ⚠️ [Technical users](/plans/multi-tenancy/decisions/openfga-proxy.md#technical-users-and-internal-calls): besides the app key, an access token is possible.

## AI users

- An AI user is always backed by a human user, but it can have other rights.
- One person can have several AI users, for example one for administration and one for normal use.
- Each AI context says which owner groups it may use: either the human's groups, or only one fixed group. For example, `ai-normal` works in all of Anna's groups, while `ai-admin` works only in `admin-tools`.

Checked:

- ✅ [Permissions idea](/plans/ideas/permissions.md): AI use is bound to the human, with rights that can differ.
- ⚠️ W37: opencode is not an external system with its own groups.
- ⚠️ [Permissions idea](/plans/ideas/permissions.md): AI users are not always in one fixed owner group; the context decides.

## Contexts

- A user can work in several contexts, for example admin, normal engineer, or opencode.
- The entry point decides which contexts are possible: the web BFF allows admin and normal user; the [opencode BFF](/plans/platform-2.0/initiative.md#opencode-bff) allows only AI contexts, such as `ai`, `ai-normal` and `ai-admin`.
- Some contexts are predefined, others can be configured.
- The admin context itself is the right to see all owner groups.
- A technical user is bound to exactly one context. If a script needs other rights, it gets a second technical user.

Checked:

- ⚠️ W5, W13 and the 1.0 BFF roles: admin is no longer a permanent role but a context the user works in. The admin context replaces `admin:all-groups:access`.
- ✅ [Technical users](/plans/multi-tenancy/decisions/openfga-proxy.md#technical-users-and-internal-calls): one context fits their one fixed owner group.
- ➕ Neither the original plan nor 1.0 has contexts.

# Open issues

1. **Contexts in OpenFGA:** every check then asks about a user in a context, not only about a user. Open until the OpenFGA model is designed. Two ways: each context is its own identity in OpenFGA (`anna/ai-normal`), or the context is passed with the check and rights carry a condition.
2. **AI users and owner groups:** decided, see [AI users](#ai-users): the context decides.

[^mt]: multi-tenancy plan
