---
tags: [refactoring, migration, typescript, jsonconfig]
verified: 2026-12-17
proposed_by: "Claude Code, Opus 5.5"
---

# Modernizing a legacy adapter: the target layout and what must stay identical

An adapter with `main.js`, `lib/*.js`, a `gulpfile.js` and an HTML admin (`index_m.html` with `words.js`) can be brought to the current standard in stages. Treat the work as a translation, not a redesign. Existing installations depend on the old names, so these stay exactly as they are:

- object IDs and state roles
- the keys of `native` and their default values
- the command names the adapter answers in `onMessage`, because user scripts call them with `sendTo`

If you find a real bug while translating, fix it in a separate commit, so the migration diff stays reviewable. Mark old behaviour that looks wrong but is intended with a comment in the new code.

## Target layout

| Before | After |
|---|---|
| `main.js`, `lib/*.js` | `src/main.ts`, `src/lib/*.ts`, compiled to `build/` |
| `"main": "main.js"` | `"main": "build/main.js"`, `"files": ["build/", "admin/", "io-package.json", "LICENSE"]` |
| everything in git | build output (`build/`, built admin) in `.gitignore`, `common.nogit: true` in `io-package.json` |
| `gulpfile.js` and `gulp` | `tasks.ts`, or nothing if no build step besides `tsc` is left |
| `admin/index_m.html`, `admin/words.js` | `admin/jsonConfig.json` and `admin/i18n/<lang>.json` |
| `common.materialize: true` | `common.adminUI: { "config": "json" }` |
| `.eslintrc.json`, `.prettierrc.json` | `eslint.config.mjs`, `prettier.config.mjs` from `@iobroker/eslint-config` |
| `@iobroker/legacy-testing` | the newest `@iobroker/testing` |
| `chai`, `should`, `expect` | `node:assert/strict` |
| `"engines": { "node": ">=18" }` or similar | the minimum of the current js-controller, `>=22.22.2` for js-controller 8 |
| `request` | `axios` or the built-in `fetch` |
| `.npmignore` | deleted, `files` in `package.json` decides |
| (none) | `tsconfig.json` for type checking, `tsconfig.build.json` for the build |
| (none) | `src/lib/adapter-config.d.ts` for a typed `this.config` |

## Order

1. Take stock: every `native` key with type and default, every event handler, every `sendTo` command, npm modules without typings, and everything the `gulpfile.js` does besides translating.
2. Toolchain: `package.json`, `tsconfig*.json`, ESLint and Prettier.
3. `gulpfile.js` to `tasks.ts`.
4. HTML admin to JsonConfig.
5. JavaScript to TypeScript in `src/`.
6. `io-package.json`, tests, GitHub workflow, changelog.

Run `npm run build`, `npm run lint` and `npm run test:package` after every stage. At the end, start the adapter in a real installation, open its configuration dialog and save it once.

The refactoring of `ioBroker.hm-rega` (commit `adbf876`) contains such a migration in one commit and serves as a file-by-file blueprint.

## Sources

- https://github.com/ioBroker/ioBroker.hm-rega/commit/adbf876
- https://github.com/ioBroker/ioBroker.example/tree/master/TypeScript
- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/M5000_Code.js#L1291-L1303
- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/M0000_PackageJson.js#L162
- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/M9000_GitNpmIgnore.js#L435
