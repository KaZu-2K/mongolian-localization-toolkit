# Roadmap

This roadmap describes possible work, not a promise of delivery.

## Current gaps at v0.1.0

- PyPI publication is pending; the verified GitHub release wheel is the current installation route.
- The CLI supports flat JSON and locale-column CSV. Gettext PO and Godot engine import are not supported or verified.
- The public API snapshot shows no external issues or merged contributors; dependent-repository and package counts remain unmeasured. Release downloads are not unique-user evidence.

## 30 days

- Keep installation instructions aligned with the available release wheel; when PyPI publishing is unblocked, verify a fresh install and update the primary install path.
- Triage the first genuine report about JSON parsing, placeholders, or diagnostics; add a synthetic regression case only for confirmed behavior.
- Retest the browser demo at desktop and mobile widths after layout changes.

## 60 days

- Add gettext PO support only if a real consumer needs it and round-trip behavior can be tested with actual gettext tooling.
- Review any real external issue and adjust format or placeholder work to the observed reproduction.

## 90 days

- Refresh public issue, merged-contributor, release, and dependency evidence; keep unavailable dependent counts unknown.
- Reassess demand from Mongolian and other underrepresented-language users before adding a format adapter.
- Publish adoption evidence only from public, verifiable projects and contributions; do not infer users from release downloads.

No upstream integrations or external contributions are claimed by this release.

