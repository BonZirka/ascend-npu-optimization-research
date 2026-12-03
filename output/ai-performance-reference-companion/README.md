# AI systems reference companion

Open [the topic guide](index.html) beside the proprietary presentation. It contains ten independent reference entries rather than a talk sequence. Use the term index or search to jump to the relevant work, then enlarge the source figure or follow the code/source links during discussion.

[Markdown entry point](START-HERE.md) · [Figure provenance](authoring/figure-sources.json)

## What is included

- Original paper/documentation figures, with source and page/version attribution.
- Walkthroughs of the examples, concrete input/output and responsibility boundaries.
- Evidence limits and discussion questions, separated from described capabilities.
- Editable Markdown notes, linked to the deeper reviews already in the vault.

The self-contained HTML embeds all thirteen figures. It opens directly in a browser without a server or internet connection. Original-paper and pinned-source links still need access to those resources. Vault links work from this directory; if the HTML is moved elsewhere, use its online source links instead.

The previous [standalone overview deck](../ai-performance-field-overview/README.md) is retained as an earlier iteration. The reference companion is the primary material for following and discussing the proprietary presentation. No mapping to its private slide numbers is assumed.

## Editing

Edit `notes/*.md` to change the entries. `authoring/topics.json` controls the topic names, order and search cues. `authoring/build.mjs` generates `index.html` from those files and embeds the attributed assets.

Using the bundled Node runtime and package directory:

```sh
RUNTIME_NODE_MODULES=/path/to/bundled/node_modules /path/to/bundled/node authoring/build.mjs
```

The normal rebuild uses the committed assets and does not download anything. To re-extract PDF figures, use `authoring/extract_figures.py` with `RESEARCH_VAULT` and `PDFTOPPM` set. It also needs a local checkout of the pinned Hyperloom source through `HYPERLOOM_SOURCE`. TileRT images are the original public article images identified in `figure-sources.json`; obtain them separately if refreshing assets. Paper figures are cropped from source pages without altering their content. Third-party figures remain attributed to their original authors; attribution does not relicense them.

The browser guide offers **Print / save PDF** for a reading copy of all entries. That printout is reference reading, not a replacement slide deck. Keep temporary renders/screenshots outside the vault.

## Evidence status

Prepared 2026-12-03 from the reviewed paper versions, pinned source and public documentation named in each entry. No cited benchmark or complete toolchain was executed for this companion. Questions and possible transfers to Ascend remain open; they are not new project decisions.
