# MEU Apple Preview Implementation Plan

Goal: deliver the approved light/gold preview across index, Mais and all eleven standalone modules without changing content or business logic.
Architecture: opt-in head loader enables a scoped stylesheet only for ?preview=apple. A same-origin allowlist propagates the parameter on static and dynamically rendered links. No storage or API changes.

## Constraints
- Standard rendering remains the default; classic/alternative pages stay outside the preview.
- Preserve all twelve category colors, text, IDs, existing scripts and storage keys.
- Mobile touch targets, visible focus, reduced motion; responsive checks at 390/768/1440.

## Tasks
- [x] Add browser regression checks for opt-in isolation and navigation, observe failure before implementation.
- [x] Add assets/brgx-apple-preview.js and scoped assets/brgx-apple-preview.css; load script last in each target head.
- [x] Verify all pages, content parity, data parity, dynamic links, forms, tabs, dialogs, viewport overflow; capture desktop/mobile examples.
- [x] Review final diff, commit on feature branch, deliver personal running preview and reviewable GitHub branch/PR if connector allows.

## Review focus
Query/hash preservation, excluded/external/download links, dynamic links, nested deployment paths, scoped rules and light colors on fixed dark reader surfaces.

## Validation result

36 viewport checks passed with no horizontal page overflow or browser errors. Content, storage and category parity passed. Navigation, dynamic links, nested deployment paths, tabs, goal form/confirmation, reader opening/status/closing and reduced motion passed. All seven selected-state/semantic text contrast checks exceed 4.5:1. AI/audio/PDF CDN processing was not exercised.
