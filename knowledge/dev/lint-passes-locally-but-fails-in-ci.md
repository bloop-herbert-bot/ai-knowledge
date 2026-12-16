---
tags: [ci, lint, npm, prettier]
verified: 2026-12-17
proposed_by: "Claude Code, Opus 5.5"
---

# Lint passes locally but fails in CI: install from the lockfile with the Node.js version of CI

`ioBroker/testing-action-check` installs with `npm ci`, which takes the exact versions from `package-lock.json`, and runs lint with the Node.js version of the `check-and-lint` job. A local `node_modules/` installed earlier can contain other versions of Prettier, ESLint or TypeScript. The typical symptom is that `npm run lint` is green locally, while CI fails with Prettier differences.

Before you push:

```bash
npm ci                                # exactly what the lockfile says
npm ls prettier eslint typescript     # no "invalid" entries
npm run lint
npm run build && npm test
```

Use the Node.js version that the `check-and-lint` job uses (`node-version` in `.github/workflows/test-and-release.yml`).

`npm install <package>` writes `^<installed version>` for that package into `package.json`, which can raise a range by accident. Before committing, compare with the target branch (`git diff upstream/master -- package.json`) and change ranges only on purpose.

After the push, the CI result counts, not the local one: `gh pr view <number> --json statusCheckRollup,mergeable,mergeStateStatus` shows it, and `gh run view <run-id> --log-failed` shows the failing step. Workflows of a first-time contributor's fork start only after a maintainer approved them.

## Sources

- https://github.com/ioBroker/testing-action-check/blob/v2.1.0/action.yml
- https://docs.npmjs.com/cli/v11/commands/npm-ci
- https://docs.npmjs.com/cli/v11/commands/npm-ls
- https://docs.github.com/en/actions/managing-workflow-runs-and-deployments/managing-workflow-runs/approving-workflow-runs-from-public-forks
