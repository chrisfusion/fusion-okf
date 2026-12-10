---
type: Contract
title: Trusted identity headers
description: Headers the BFFs set on proxied requests to carry the caller's identity and owner groups, and the rules for trusting them.
tags: [bff, ext-bff, wizard, forge, index, weave, security, contract]
x-fusion-release: "1.0"
status: stable
generated: { by: claude-code/opus-5.5, at: 2026-12-10T12:15:45Z }
verified:
  - { by: human:chrisfusion, at: 2026-11-23T12:47:41Z }
  - { by: human:chrisfusion, at: 2026-12-10T12:21:51Z }
sources:
  - { id: bff, resource: repo://fusion-bff/CLAUDE.md, title: fusion-bff CLAUDE.md }
  - { id: extbff, resource: repo://fusion-ext-system-bff/CLAUDE.md, title: fusion-ext-system-bff CLAUDE.md }
  - { id: shared, resource: repo://fusion-shared/CHANGELOG.md, title: fusion-shared CHANGELOG }
  - { id: wizard, resource: repo://fusion-wizard/CLAUDE.md, title: fusion-wizard CLAUDE.md }
---

# Headers

| Header | Set by | Meaning |
|---|---|---|
| `X-User-ID` | [fusion-bff](/services/fusion-bff.md) | OIDC subject / user id |
| `X-User-Email` | fusion-bff | user email |
| `X-User-Groups` | fusion-bff | owner groups of the user, comma-separated - forwarded only, no service enforces them |
| `X-System-ID`, `X-System-Name` | [fusion-ext-system-bff](/services/fusion-ext-system-bff.md) | machine client identity |
| `X-Request-ID` | BFF logging middleware | request correlation |

[^bff][^extbff]

Planned: three more scope headers and enforcement in the services - see the [multi-tenancy design](/plans/multi-tenancy/design.md).

# Trust rules

- The BFF strips all identity headers from incoming client requests before setting them from the session or token.
- The BFF calls upstreams with its **own** service-account token; the headers only describe the human behind the call.
- [fusion-wizard](/services/fusion-wizard.md) stamps `createdBy` from `X-User-ID` only for allowlisted BFF service accounts.[^wizard]
- forge and index do not read the headers ([issue](/issues/trusted-headers-not-consumed.md)).[^bff]
- The `ownership` package of [fusion-shared](/services/fusion-shared.md) already parses, strips and caps these headers (at most 100 groups), but no service uses it yet.[^shared]

See [owner group](/glossary/owner-group.md).

[^bff]: fusion-bff CLAUDE.md
[^extbff]: fusion-ext-system-bff CLAUDE.md
[^shared]: fusion-shared CHANGELOG
[^wizard]: fusion-wizard CLAUDE.md
