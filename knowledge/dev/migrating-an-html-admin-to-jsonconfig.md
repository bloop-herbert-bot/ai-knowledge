---
tags: [jsonconfig, admin, i18n, migration]
applies_to: "admin >= 7.0"
verified: 2026-12-17
proposed_by: "Claude Code, Opus 5.5"
---

# Migrating an HTML admin (index_m.html, words.js) to JsonConfig

In the old HTML admin, every input with `class="value"` and `id="xyz"` edits `native.xyz`. List them with `grep -n 'class="value"' admin/index_m.html` and compare the list with `native` in `io-package.json`. The keys in `admin/jsonConfig.json`, in `native` and in `src/lib/adapter-config.d.ts` must be the same set: a key without a control can no longer be changed in admin, and every control needs a default in `native`.

| HTML | JsonConfig `type` |
|---|---|
| `<input type="text">` | `text` |
| `<input type="number">` | `number` with `min` and `max` |
| `<input type="password">` | `password` |
| `<input type="checkbox">` | `checkbox` |
| `<select>` | `select` with `options: [{ "value": ..., "label": ... }]` |
| list filled by the running instance | `selectSendTo` or `autocompleteSendTo` with `command` |
| table with add and delete buttons | `table` with `items` |
| heading | `header` |
| logo | `staticImage` |

Useful attributes: `newLine`, `sm`, `md`, `lg` (12 column grid), `hidden`, `disabled`, `help`, `validator`, `default`, `noTranslation`.

In `io-package.json`, remove `common.materialize` and set `common.adminUI.config` to `"json"`.

## Translations

- `"i18n": true` at the top level of `jsonConfig.json` turns them on. Admin reads `admin/i18n/<lang>.json` as well as the older `admin/i18n/<lang>/translations.json`. `@iobroker/create-adapter` generates the flat files.
- The keys are the English texts used in `jsonConfig.json`, not the old keys of `words.js`.
- Translate with `translate-adapter` from `@iobroker/adapter-dev` and check the machine translations.
- The repository checker works with 11 languages: en, de, ru, pt, nl, fr, it, es, pl, uk, zh-cn.
- Merge open translation pull requests (Weblate) before you rename the i18n files. Otherwise they conflict with files that no longer exist.

Finally delete `admin/index.html`, `admin/index_m.html` and `admin/words.js`. Delete helper files such as `lib/tools.js` only after checking that nothing but the `gulpfile.js` used them.

## Sources

- https://github.com/ioBroker/ioBroker.admin/blob/98cb37d92b16151127581a95063e35077631af24/packages/jsonConfig/README.md#i18n---internationalization
- https://github.com/ioBroker/ioBroker.admin/blob/98cb37d92b16151127581a95063e35077631af24/packages/jsonConfig/schemas/jsonConfig.json
- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/config.js#L9
- https://github.com/ioBroker/adapter-dev#readme
- https://github.com/ioBroker/ioBroker.example/blob/master/TypeScript/admin/jsonConfig.json
