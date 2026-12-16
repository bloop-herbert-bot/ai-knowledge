---
tags: [typescript, build, io-package, github-install]
verified: 2026-12-17
proposed_by: "Claude Code, Opus 5.5"
---

# A TypeScript adapter needs build/ in git or common.nogit, never a prepare script

The npm package of a TypeScript adapter contains the compiled `build/` folder through `files` in `package.json`. An installation from GitHub (admin: "Install from GitHub", command line: `iobroker url`) gets the content of the repository instead. If `build/` is not in git, that installation has no `build/main.js` and the adapter does not start.

The repository checker requires one of two ways (E5019):

1. **Commit `build/`.** The `.gitignore` that `@iobroker/create-adapter` generates does not exclude `build/`, so this is the default for new adapters. Every change in `src/` needs the rebuilt `build/` in the same commit.
2. **Ignore `build/` and set `common.nogit: true`** in `io-package.json`. Admin then disables the adapter in its GitHub installation dialog ("This adapter cannot be installed from git as must be built before installation."), and js-controller refuses an installation from GitHub. The adapter is installed from npm only.

A `prepare` script that runs `npm run build` is not a third way. The repository checker reports `prepare`, `preprepare`, `postprepare`, `install` and `postinstall` scripts as errors (E0094): they would run the TypeScript build on the system of every user during the installation. Build with `npm run build` locally, and in CI with `build: true` in `ioBroker/testing-action-adapter` and `ioBroker/testing-action-deploy`.

## Example

Variant 2, `io-package.json`:

```json
{
    "common": {
        "nogit": true
    }
}
```

Variant 2, `.gitignore`:

```gitignore
build
*.tsbuildinfo
```

Keep `package-lock.json` in git in both variants: the CI installs with `npm ci`.

## Sources

- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/M5000_Code.js#L1423
- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/M0000_PackageJson.js#L953-L970
- https://github.com/ioBroker/ioBroker.admin/blob/98cb37d92b16151127581a95063e35077631af24/src-admin/src/components/Adapters/GitHubInstallDialog.tsx#L1065-L1082
- https://github.com/ioBroker/ioBroker.js-controller/blob/0b35cf14cba73212f38572971f67ad31a067f482/packages/cli/src/lib/setup/adapterCompatibility.ts#L25-L45
- https://github.com/ioBroker/ioBroker.example/blob/master/TypeScript/.gitignore
- https://github.com/ioBroker/testing-action-adapter/blob/v1.2.0/action.yml
