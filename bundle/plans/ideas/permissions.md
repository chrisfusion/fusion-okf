---
type: Idea
title: Permissions and rights
description: Every resource is controlled by an OpenFGA-based permission system; human, technical and AI users, owner groups as in multi-tenancy, and rights on owner groups and single resources instead of global roles.
tags: [permissions, openfga, multi-tenancy, auth]
x-fusion-release: "2.0"
x-fusion-lifecycle: accepted
x-fusion-canonical: okf
status: draft
generated: { by: human:chrisfusion, at: 2026-12-10T23:59:59Z }
---

Permissions and rights are part of multi-tenancy. This idea will change the [multi-tenancy initiative](/plans/multi-tenancy/initiative.md). It is accepted; the details are decided in [OpenFGA behind fusion-authorization](/plans/multi-tenancy/decisions/openfga-proxy.md) and [contexts](/plans/multi-tenancy/decisions/contexts.md).

# Assumptions

- **User types:** there are several types of users.
  - **Human users:** a human user is always unique, so every human user has an identifier.
  - **Technical users:** scripts or CI pipelines that use Citadel from outside over the API, with an API key or an access token. They are not Kubernetes service accounts. A technical user always has exactly one responsible human, who is only used for logging. A technical user can have different rights than its responsible user ([technical users](/plans/multi-tenancy/decisions/openfga-proxy.md#technical-users-and-internal-calls)).
  - **AI-related users:** users can use AI tools such as opencode. This usage is always bound to the human user, but its rights can differ from that user's. One person can have several AI users, for example for administration and for normal use ([contexts](/plans/multi-tenancy/decisions/contexts.md)).
  - A technical user belongs to exactly one fixed owner group and works in exactly one context. For an AI user, the [context](/plans/multi-tenancy/decisions/contexts.md#ai-users) decides: either the human's owner groups or one fixed group.
- **OpenFGA:** permissions are handled strictly with OpenFGA.
- **Every resource is controlled by the permission system:** for example, a running WeaveApp belongs to a user, and an index artifact belongs to a user.
  - The user is recorded so it's known who created or changed a resource, by the [audit service](/plans/platform-2.0/initiative.md#audit-service).
  - Access, however, comes from the owner group, so resources can be limited. If the user who created a resource leaves its owner group, they have no further access to it.
- **Owner groups:** a user belongs to at least one [owner group](/glossary/owner-group.md). Following the basic multi-tenancy idea, the owner group manages who may use a resource.
  - A resource always belongs to exactly one owner group.
  - The owner group can be changed, through the separate move action from the multi-tenancy plan (W15), not through a normal edit.
  - An owner group that is still used by at least one resource cannot be deleted.
  - A user always has a default owner group, as in the multi-tenancy plan: the preferred owner group if one is set, otherwise the personal group (W3, W14).
  - When a user leaves, the process from the multi-tenancy plan applies (W19): admins move the resources of the personal group away and then mark the group as retired. Its name stays reserved, and the same user gets it back on return.
- **Rights (OpenFGA concept):** rights follow the OpenFGA concept and not the multi-tenancy plan's global roles.
  - Rights can be assigned on owner groups and on single resources. For example, a user may read the artifacts of one group, edit a few artifacts of another, and edit one particular artifact. Two members of the same group can have different rights.
  - This replaces two things from the multi-tenancy plan: global roles (W5) and the `rw`/`ro` mode per group (W24).
  - `admin:all-groups:access` (W13) is replaced by the [admin context](/plans/multi-tenancy/decisions/contexts.md#contexts): working in the admin context is itself the right to see all owner groups.
  - `<svc>:owner:change` (W15) stays as a concept.

# Requirements

- **Access overview:** there is a fast way to get an overview of which user can see what (answered by [fusion-authorization](/plans/multi-tenancy/decisions/openfga-proxy.md#access-overview)). Common filters, for example:
  - all resources user xyz has access to
  - all users who have access to this resource
  - all resources a group has access to
