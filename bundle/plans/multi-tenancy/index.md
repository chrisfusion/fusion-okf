# Multi-tenancy (owner groups)

## Concepts

* `2.0` **proposed** [Multi-tenancy design](design.md) - Header contract from the BFF, the shared ownership package and the behaviour every service with owned resources implements.
* `2.0` **in-progress** [Multi-tenancy (owner groups)](initiative.md) - Every resource gets exactly one owner group, and each service enforces visibility and write access from the scope the BFF forwards - Linux-style groups for the platform.

## Subdirectories

* [changes](changes/index.md) - What the initiative changes in each repository.
* [decisions](decisions/index.md) - Decisions of this initiative.
* [milestones](milestones/index.md) - Milestones of this initiative; each lists the changes and tasks it contains.
* [tasks](tasks/index.md) - Work items with lifecycle, milestone and dependencies.
