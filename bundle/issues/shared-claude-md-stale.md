---
type: Known Issue
title: fusion-shared CLAUDE.md does not list the released packages
description: The CLAUDE.md of fusion-shared lists ownership as a library still to come, although v0.1.0 (ownership) and v0.2.0 (listquery) are released, and its document list misses ownership-package-plan.md.
resource: repo://fusion-shared/CLAUDE.md
tags: [shared, docs, stale-docs]
x-fusion-release: "1.0"
x-fusion-resolution: unresolved
status: draft
generated: { by: claude-code/opus-5.5, at: 2026-12-10T12:15:45Z }
sources:
  - { id: shared, resource: repo://fusion-shared/CLAUDE.md, title: fusion-shared CLAUDE.md }
  - { id: changelog, resource: repo://fusion-shared/CHANGELOG.md, title: fusion-shared CHANGELOG }
---

# Detail

- The layout section of the CLAUDE.md in [fusion-shared](/services/fusion-shared.md) still reads `planned first: ownership`.[^shared]
- The CHANGELOG has `ownership` released in 0.1.0 (2026-10-06) and `listquery` in 0.2.0 (2026-10-27).[^changelog]
- `listquery` is not mentioned in the CLAUDE.md at all.
- The CLAUDE.md lists `docs/multi-tenancy.md` and `docs/logging_principles.md`, but not `docs/ownership-package-plan.md`.

# Impact

An agent that reads only the CLAUDE.md may write its own owner-group or list-query code instead of using the released packages.

# Fix

- Update the layout section to list both packages with their versions.
- Add the missing document.

[^shared]: fusion-shared CLAUDE.md
[^changelog]: fusion-shared CHANGELOG
