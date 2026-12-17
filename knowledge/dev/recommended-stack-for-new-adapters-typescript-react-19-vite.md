---
tags: [typescript, react, vite, create-adapter]
verified: 2026-12-17
proposed_by: "Claude Code, Opus 5.5"
---

# Recommended stack for a new adapter: TypeScript, and React 19 with TypeScript and Vite for its GUI

The ioBroker maintainers recommend this stack for new adapters:

- **Adapter code in TypeScript**, compiled to `build/`. In `@iobroker/create-adapter` choose the language "TypeScript", not "JavaScript" and not "TypeScript (without build)". Keep `build/` out of git and set `common.nogit: true` (see the entry about keeping build output out of git).
- **Own GUI with React 19, TypeScript and Vite**: a settings page that JsonConfig cannot express, a tab, vis-2 widgets. That is what create-adapter generates for a React admin UI. Its `src-admin/` uses React 19 and Vite, written in TypeScript even when the adapter itself is JavaScript.
- **Settings page with JsonConfig** (`admin/jsonConfig.json`) when the standard controls are enough. It needs no GUI code at all and is the default answer of create-adapter.

Start new adapters from create-adapter or from the matching folder of `ioBroker.example` (`TypeScript`, `TypeScriptReact`, `TypeScriptVIS`), not from an old adapter. Older adapters often still use JavaScript, Materialize HTML pages, webpack, craco or an older React; carry those over only when you maintain that adapter.

## Example

`ioBroker.example/TypeScriptReact/src-admin/package.json` (excerpt, 2026-12-17):

```json
{
    "dependencies": { "react": "^19.3.1", "react-dom": "^19.3.1" },
    "devDependencies": { "@vitejs/plugin-react": "^6.3.1", "typescript": "~6.0.3", "vite": "^8.4.4" }
}
```

## Sources

- https://github.com/ioBroker/ioBroker.example/tree/master/TypeScriptReact
- https://github.com/ioBroker/ioBroker.example/blob/master/TypeScriptReact/src-admin/package.json
- https://github.com/ioBroker/create-adapter/blob/master/src/lib/guiProjects.ts
- https://github.com/ioBroker/create-adapter/blob/master/src/lib/core/questions.ts
