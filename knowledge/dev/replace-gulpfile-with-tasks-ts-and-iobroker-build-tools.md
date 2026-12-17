---
tags: [gulp, build, build-tools, migration]
verified: 2026-12-17
proposed_by: "Claude Code, Opus 5.5"
---

# Replace gulpfile.js with tasks.ts and @iobroker/build-tools

The repository checker warns about a `gulpfile.js` (W5013, or S5031 when `@iobroker/adapter-dev` is already used). The create-adapter guide below replaces the translation tasks with `translate-adapter`. `updateReadme` and `updatePackages` are done by `@alcalzone/release-script`, and `adminWords2languages` and `adminLanguages2words` disappear with `admin/words.js`. Before you delete the file, check whether it does anything else.

If a real build step remains, for example building a React admin from `src-admin/`, building widgets or copying assets, put it into a `tasks.ts` that uses `@iobroker/build-tools`. Do not move it back into a `gulpfile.js` or into a chain of `&&` in the `build` script. Only an adapter with JsonConfig and no step besides `tsc` needs no `tasks.ts` at all.

`@iobroker/build-tools` exports `deleteFoldersRecursive`, `copyFiles`, `copyFolderRecursiveSync`, `readDirRecursive`, `collectFiles`, `npmInstall`, `tsc`, `buildReact`, `buildCraco`, `patchHtmlFile`, `copyWidgetsFiles` and `ignoreWidgetFiles`.

`ioBroker.modbus` runs its `tasks.ts` with `ts-node` and a `tsconfig.tasks.json`. `ioBroker.scheduler` runs it with `tsx` and needs no extra tsconfig. With `ts-node`, clear `process.execArgv` first: processes started with `child_process.fork()` (vite) inherit the ts-node arguments, run in `src-admin/` and fail there with `TS5083`, because the relative tsconfig does not exist in that folder.

Separate scripts per step (`0-clean`, `1-npm`, `2-build`, `3-copy`) let you repeat one stage when the admin build fails.

## Example

```ts
import { buildReact, copyFiles, deleteFoldersRecursive, npmInstall } from '@iobroker/build-tools';

process.execArgv = []; // only needed with ts-node, see above

deleteFoldersRecursive(`${__dirname}/admin`, ['myadapter.png', 'jsonConfig.json', 'i18n']);
npmInstall(`${__dirname}/src-admin`)
    .then(() => buildReact(`${__dirname}/src-admin/`, { rootDir: __dirname, vite: true }))
    .then(() => copyFiles(['src-admin/build/**/*'], 'admin/'))
    .catch((e: unknown) => {
        console.error(`Cannot build: ${e as string}`);
        process.exit(1);
    });
```

## Sources

- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/M5000_Code.js#L1291-L1303
- https://github.com/ioBroker/build-tools
- https://github.com/ioBroker/ioBroker.modbus/blob/master/tasks.ts
- https://github.com/ioBroker/ioBroker.scheduler/blob/master/tasks.ts
- https://github.com/ioBroker/create-adapter/blob/master/docs/updates/20211018_adapter-dev.md
- https://github.com/AlCalzone/release-script#readme
