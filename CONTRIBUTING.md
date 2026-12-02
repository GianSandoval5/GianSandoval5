# Contributing to GIAN OS

Thanks for helping improve GIAN OS, an open-source interactive engineering portfolio.

## Getting started

- Search existing issues before reporting a problem.
- For a bug, include the affected page, browser or device, reproduction steps and expected behavior. Remove personal data from screenshots.
- For a feature, explain the user benefit and proposed scope before making a large change.

## Local development

From the repository root, preview the static web experience:

```sh
python3 -m http.server 8000 --directory web
```

Open http://localhost:8000. See [web documentation](web/README.md) for deployment and implementation details.

Run the relevant existing checks from the repository root:

```sh
node web/test.mjs
python3 engine/gian_os.py --check
```

## Pull requests

Keep changes focused, describe what changed and how it was verified, and include screenshots for visual changes. Preserve accessibility, light and dark themes, and the privacy boundaries of the public snapshot. Never commit credentials or private repository data.

When developers genuinely collaborate on a commit, credit each participating author using GitHub's [co-author guidance](https://docs.github.com/en/pull-requests/committing-changes-to-your-project/creating-and-editing-commits/creating-a-commit-with-multiple-authors).
