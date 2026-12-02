# GIAN OS 3.0 — Developer Experience

Static HTML, CSS and native JavaScript; no external frontend dependencies, no backend, no access tokens exposed to visitors.

## Publication

1. In the profile repository, open Settings → Pages → Build and deployment → Source.
2. Select **GitHub Actions**. This one-time repository setting is required if Pages is not already enabled.
3. Open Actions → GIAN OS | Profile engine → Run workflow on master to create the public snapshot.
4. The successful profile engine run triggers GIAN OS | Deploy Developer Experience automatically. If needed, run the deployment workflow manually on master.
5. Use the deployment URL shown by GitHub Pages.

Default project-site URL: https://giansandoval5.github.io/GianSandoval5/

The deployment stages only the five public web files; no source credentials or private repository information is copied. The data exporter retains prior successful values if a source fails. The application labels partial data, and the snapshot timestamp refers to the latest successful partial or full refresh.

## Local preview

From the root of the repository, run `python3 -m http.server 8000 --directory web`, then open http://localhost:8000. No credentials required for preview. Run `node web/test.mjs` and `python3 engine/gian_os.py --check` to verify logic and SVG generation.

The terminal is a local allowlisted command interpreter, not a shell. The profile assistant is deterministic and rule-based, not an AI API. The contribution city uses canvas projection and public calendar counts. The developer game score is local to the current session.
