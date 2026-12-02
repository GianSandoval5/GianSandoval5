# Contributing to GIAN OS

Thanks for helping improve GIAN OS, an open-source interactive engineering portfolio.

## Getting started

- Search existing issues before reporting a problem.
- For a bug, include the affected page, browser or device, reproduction steps and expected behavior. Remove personal data from screenshots.
- For a feature, explain the user benefit and proposed scope before making a large change.

## Local development

### Prerequisites

Use Python 3.10+ and Node.js 22+ as recommended local development baselines. The [CI workflow](.github/workflows/gian-os.yml) currently uses the preinstalled runtimes on `ubuntu-latest` rather than pinning versions, so these recommendations are not a verified minimum-version compatibility guarantee. If your environment differs, report the versions when submitting an issue.

Verify your installed runtimes:

```sh
python3 --version
node --version
```

### Preview

From the repository root, preview the static web experience:

```sh
python3 -m http.server 8000 --directory web
```

Open http://localhost:8000. See [web documentation](web/README.md) for deployment and implementation details.

### Validation

Run the same validation commands as CI from the repository root:

```sh
python3 engine/gian_os.py --check
node --check web/app.js
node --check web/core.js
node web/test.mjs
```

A successful run has exit code 0 for every command. The Python check prints `SVG validation and offline render checks passed`; the two JavaScript syntax checks normally produce no output; the web tests print `Developer Experience tests passed`. If any command fails, fix the underlying issue before submitting a pull request and include the failing command and error output in your report. The offline validation commands do not require a GitHub token.

## Pull requests

Keep changes focused, describe what changed and how it was verified, and include screenshots for visual changes. Preserve accessibility, light and dark themes, and the privacy boundaries of the public snapshot. Never commit credentials or private repository data.

When developers genuinely collaborate on a commit, credit each participating author using GitHub's [co-author guidance](https://docs.github.com/en/pull-requests/committing-changes-to-your-project/creating-and-editing-commits/creating-a-commit-with-multiple-authors).
