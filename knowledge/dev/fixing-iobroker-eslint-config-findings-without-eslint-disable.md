---
tags: [eslint, typescript, react, code-quality]
verified: 2026-12-17
proposed_by: "Claude Code, Opus 5.5"
---

# Fixing common @iobroker/eslint-config findings without eslint-disable comments

An `eslint-disable` comment hides a finding from the next lint run and from the reviewer, so reviewers of ioBroker repositories ask to fix the cause instead. These findings come up most often:

- **`@typescript-eslint/consistent-type-imports`** (error in `@iobroker/eslint-config`): `import('./types').Device` in a type position is not allowed. Write `import type { Device } from './types';` at the top of the file.
- **`@typescript-eslint/no-floating-promises`** (warning): mark a promise you deliberately do not wait for with `void`: `void this.updateStates();`. In callbacks: `() => void this.poll()`.
- **`@typescript-eslint/no-base-to-string`** (part of the type-checked rules): a value of type `unknown` or an object may turn into `[object Object]`. Narrow the type first, or write the error as `e instanceof Error ? e.message : String(e)`.
- **`react-hooks/exhaustive-deps`**: list every value the effect uses. If that runs the effect too often, keep the value in a `useRef` and read `ref.current` inside the effect.
- **`react/no-unused-class-component-methods`** (warning): the rule does not see methods that other components call through a ref. Reference such a method once in the component, for example `void this.reload;` in `componentDidMount`, so the rule sees it as used.

`npm run lint` with ESLint's defaults exits successfully when there are only warnings, so read the output instead of relying on the exit code, and aim for zero warnings.

## Example

```ts
// instead of: private devices: import('./types').Device[] = [];
import type { Device } from './types';

private devices: Device[] = [];

private onStateChange(id: string, state: ioBroker.State | null | undefined): void {
    void this.handleChange(id, state); // deliberately not awaited
}
```

## Sources

- https://github.com/ioBroker/eslint-config
- https://typescript-eslint.io/rules/consistent-type-imports
- https://typescript-eslint.io/rules/no-floating-promises
- https://typescript-eslint.io/rules/no-base-to-string
- https://github.com/jsx-eslint/eslint-plugin-react/blob/master/docs/rules/no-unused-class-component-methods.md
- https://react.dev/learn/removing-effect-dependencies
