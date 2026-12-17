---
tags: [typescript, esm, commonjs, dependencies]
applies_to: "typescript >= 5.3"
verified: 2026-12-17
proposed_by: "Claude Code, Opus 5.5"
---

# Loading an ESM-only npm package from a CommonJS TypeScript adapter

Adapters compiled with `"module": "Node16"` and without `"type": "module"` in `package.json` are CommonJS; the compact mode export at the end of `main.ts` needs `module.exports`. More and more npm packages are ESM-only. `npm view <package> type exports` shows it: `type = module` means ESM-only.

A static import of such a package fails at compile time:

- `TS1479: The current file is a CommonJS module whose imports will produce 'require' calls; however, the referenced file is an ECMAScript module and cannot be imported with 'require'.`
- A type-only import fails with `TS1541: Type-only import of an ECMAScript module from a CommonJS module must have a 'resolution-mode' attribute.`

Load the value with a dynamic `import()` and take the type from a type-only import with `resolution-mode`. With `Node16` TypeScript keeps `import()` in the output instead of turning it into `require()`. Check that once after the first build with `grep -n "import(" build/main.js`. Do not switch `module` to `commonjs` later: then TypeScript rewrites `import()` to `require()`.

Since Node.js 22.12, `require()` can load ESM without top-level await. With `engines.node` at `>=22.22.2`, the minimum of js-controller 8, the runtime error `ERR_REQUIRE_ESM` therefore no longer appears. The compile errors above still do, so the dynamic import stays the way to go. Checked with TypeScript 6.0.3 and Node.js 22.23.

- `typeof import('package').Client` as a field type breaks `@typescript-eslint/consistent-type-imports`, an error in `@iobroker/eslint-config`. Use `import type`.
- Do not give the imported type and the loaded value the same name.
- CommonJS packages stay normal static imports.

## Example

```ts
import type { Client as ClientType } from 'esm-only-lib' with { 'resolution-mode': 'import' };

private client: ClientType | null = null;

private async connect(): Promise<void> {
    // esm-only-lib cannot be loaded with require() from this CommonJS build
    const { Client } = await import('esm-only-lib');
    this.client = new Client(this.config.host);
}
```

## Sources

- https://www.typescriptlang.org/docs/handbook/modules/reference.html
- https://www.typescriptlang.org/docs/handbook/release-notes/typescript-5-3.html
- https://nodejs.org/api/modules.html#loading-ecmascript-modules-using-require
- https://github.com/ioBroker/eslint-config
