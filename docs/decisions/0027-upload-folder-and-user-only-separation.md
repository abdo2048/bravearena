# ADR 0027 — Separate GitHub upload files from personal release materials

**Status:** Accepted — 2026-10-22
**Decision owner:** Project owner

## Context

The owner downloads the public GitHub repository with GitHub Desktop and wants a local hand-off that makes the intended transfer unambiguous: copy the files that belong at the repository root, while keeping release instructions, notes, checksums, and release attachments separate.

## Decision

Inside `/home/user/arena/public_repo/`, keep exactly two top-level folders:

- `Ask-Brave-Chat-Exporter/` contains the five files intended to become repository-root contents: `README.md`, `CHANGELOG.md`, `TECHNICAL.md`, `LICENSE`, and `Ask-Brave-Chat-Exporter.js`. The owner copies the **contents** of this folder into the downloaded repository root; the enclosing folder itself is not copied.
- `For User Only/` contains personal release instructions, the prepared v1.5.9 release description, checksums, the split diagram, and the versioned release attachment. Nothing in this folder is copied to the repository root or committed.

The v1.5.9 versioned script is uploaded as an asset on the GitHub Release, not committed under a `release-assets/` directory. Existing v1.2 and v1.5.2 assets remain attached to their original releases and are not re-uploaded.

Public wording for personal testing uses first-person voice (for example, “I tested the final v1.5.9 script and all tests passed”), without inventing a browser/manager version matrix.

The standalone Markdown converter roadmap item means converting any supplied Markdown into this project's HTML theme. It does not mean fetching Brave conversations; its limit is only that it cannot include data absent from the Markdown input.

## Consequences

- The top-level folder names tell the owner what to copy and what to keep personal.
- The existing public LICENSE remains unchanged; the supplied copy is byte-identical to the published file.
- Release creation remains a manual GitHub action by the owner. This layout does not commit, push, or publish anything.
