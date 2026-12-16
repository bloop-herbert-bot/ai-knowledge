---
tags: [testing, chai, node-assert, mocha]
verified: 2026-12-17
proposed_by: "Claude Code, Opus 5.5"
---

# Converting adapter unit tests from chai to node:assert, and what changes

Since `@iobroker/testing` 5.1.1, chai, mocha and sinon come with the testing package and should be removed from `devDependencies` (see the create-adapter guide below). Your own unit tests can keep using that chai. If you prefer no assertion library at all, Node.js brings `node:assert`, which needs no dependency and has no major versions of its own:

| chai | node:assert |
|---|---|
| `expect(x).to.equal(y)` | `assert.strictEqual(x, y)` |
| `expect(x).to.deep.equal(y)` | `assert.deepStrictEqual(x, y)` |
| `expect(x).to.be.true` | `assert.strictEqual(x, true)` |
| `expect(x).to.be.null` | `assert.strictEqual(x, null)` |
| `expect(x).to.be.ok` | `assert.ok(x)` |
| `expect(x).to.have.lengthOf(n)` | `assert.strictEqual(x.length, n)` |
| `expect(arr).to.be.empty` | `assert.deepStrictEqual(arr, [])` |
| `expect(s).to.contain(sub)` | `assert.ok(s.includes(sub))` |
| `expect(fn).to.throw()` | `assert.throws(fn)` |

What to expect when converting:

- Chai 4 and later throws on unknown properties, so a typo like `.to.be.True` was already an error (`Invalid Chai property: True. Did you mean "true"?`, checked with chai 4.5.0). Only tests written for chai 3 or earlier could pass silently.
- `expect('1').to.eql(1)` fails in chai as well; deep equality is strict for primitives. Bring expected values to the real type instead of falling back to the loose `assert.equal`.

`tests.integration()` of `@iobroker/testing` starts its own js-controller. It stops with `JS-Controller is already running! Stop it for the first test run and try again!` when another js-controller runs on the same machine. That is no error in the adapter.

## Example

```js
const assert = require('node:assert');

it('creates one instance', () => {
    assert.strictEqual(options.newInstances.length, 1);
    assert.strictEqual(options.newInstances[0].native.ipAddr, '127.0.0.1');
});
```

## Sources

- https://github.com/ioBroker/create-adapter/blob/master/docs/updates/20250831_iobroker_testing_51.md
- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/M0000_PackageJson.js#L1615-L1632
- https://nodejs.org/api/assert.html
- https://github.com/ioBroker/testing#readme
