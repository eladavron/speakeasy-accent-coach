## Summary

<!-- What does this change, and why? Link the plan step (docs/01-Plan.md §9), issue, or decision. -->

## Principles checklist

- [ ] **Always FOSS:** no proprietary, freemium, ad, payment, or tracking components. New
      dependencies, models, and data have licenses compatible with GPL-3.0.
- [ ] **Always local:** no user data leaves the device. Networking is used only to download models.
- [ ] **Always Transparent:** owner decisions (and why) are in `docs/02-Decisions.md`, plan changes
      have a revision entry, and major prompts are saved in `docs/prompts/`.
- [ ] **No junk code:** nothing dead, temporary, shimmed, placeholder, or debug-only (except an
      approved `TEMPORARY(approved: decision N.M)`).
- [ ] Tests cover the new or changed behavior, and every check passes locally (see
      CONTRIBUTING.md, "Running tests and checks locally").
- [ ] Docs are updated, with tables of contents and links current.
- [ ] This PR covers one topic, and its title follows Conventional Commits (it becomes the
      squashed commit message).
- [ ] Larger or architectural changes were agreed on in an issue first, and PRs implementing a
      plan phase are assigned to its milestone.
