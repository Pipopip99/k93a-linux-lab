# Contributing

Keep evidence separated into public source observations, third-party hardware reports, local offline results and hypotheses. Include the exact board, OS context, repository and commit for a reproducible claim. A successful RAM boot, an installed root filesystem, and an independent power-on are separate claims.

Use only synthetic fixtures. Do not commit personal data, firmware, private keys, recovery files, Apple images, device trees from a unit, unredacted logs, backups, root images or COW overlays. Keep them outside the checkout. File exclusions are a convenience and cannot detect sensitive content. The original code here uses Python's standard library. Preserve the offline, regular-file-only scope of the utilities.

Record source links, exact revisions, scope and license evidence in [NOTICE.md](NOTICE.md). If permission to redistribute is unclear, cite the source without copying any material. Keep third-party source snapshots outside the repository. For an installer policy change review the new behavior manually and verify the upstream file license before updating the revision, full-file digest, line references and reports.

Before any publication review the entire commit history, author identity, filenames, diffs and generated results. Check applicable licenses and the receiving project's contribution rules, including any rules about AI-assisted work. This project was prepared with AI assistance. No author sign-off or permission to represent another person is implied.

Run `python3 -B -m unittest discover -s tests -v`. Changes to pinned code require a manual review of the affected files, fresh evidence and explicit documentation of differences. Keep issue drafts local until publication is approved.
