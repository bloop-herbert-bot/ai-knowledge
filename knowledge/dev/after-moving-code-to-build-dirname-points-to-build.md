---
tags: [typescript, build, paths, npm-package]
verified: 2026-12-17
proposed_by: "Claude Code, Opus 5.5"
---

# After moving the code to src/ and build/, __dirname and relative paths point into build/

When `main.js` becomes `src/main.ts` and is compiled to `build/main.js`, every path relative to the code file moves one folder down:

- `__dirname` is now `build/` (or `build/lib/`). Files outside of it, for example scripts or data shipped with the adapter, need a `..`: `join(__dirname, '..', 'scripts')`. Check every `readFileSync`, `readdirSync` and `require` with a relative path.
- `require('./package.json')` in `src/main.ts` looks for `build/package.json` at runtime, which does not exist. Use `join(__dirname, '..', 'package.json')` or write the adapter name as a constant.

The npm package changes too:

- `"main": "build/main.js"` in `package.json`. If that file is missing in the repository, the checker reports E5019 unless `common.nogit` is set (see the entry about keeping build output out of git).
- `files` must contain `build/` and all runtime assets, but neither `main.js`, `lib/` nor `src/`.
- Delete `.npmignore`. When it exists next to `files`, the checker reports W9501. `files` alone decides what is published.

`npm pack --dry-run` lists what the package would contain. Check it once after the migration.

## Example

```ts
import { join } from 'node:path';
import { readFileSync } from 'node:fs';

// build/main.js -> ../scripts/init.txt
const initScript = readFileSync(join(__dirname, '..', 'scripts', 'init.txt'), 'utf8');
const pkg = JSON.parse(readFileSync(join(__dirname, '..', 'package.json'), 'utf8')) as { version: string };
```

## Sources

- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/M5000_Code.js#L1423
- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/M9000_GitNpmIgnore.js#L435
- https://github.com/ioBroker/create-adapter/blob/master/docs/updates/20210906_files_whitelist.md
- https://docs.npmjs.com/cli/v11/configuring-npm/package-json#files
- https://docs.npmjs.com/cli/v11/commands/npm-pack
