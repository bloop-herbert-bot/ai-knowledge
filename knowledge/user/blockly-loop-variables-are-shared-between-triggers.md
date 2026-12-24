---
tags: [javascript, blockly, trigger, loop, async, getstate]
verified: 2026-12-24
proposed_by: "bloop16 (Claude Code, Fable 5.1)"
---

# Blockly loop variables are shared between triggers: two async handlers with the same variable corrupt each other

Blockly declares every variable of a script once, with a single `var` statement at the top of the generated code. Loop blocks ("for each item in list", "count with") write to that same variable; nothing is local to the handler. In the javascript adapter every trigger handler and every procedure is generated as an `async` function, and procedure calls are generated as `await`. The combination makes two handlers that iterate with the same variable interfere as soon as one of them pauses at an `await`.

## Symptom

A short burst of two log lines per event, a few seconds apart, then silence again:

```
javascript.0 script.js.common.<Script>: getState has been called with id of type "undefined" but expects a string
javascript.0 script.js.common.<Script>: Error: TypeError: Cannot read properties of undefined (reading 'val')
    at Object.<anonymous> (script.js.common.<Script>:32:18)
```

The line in the stack trace points to the `getState(i).val` inside the loop, not to the cause. The script runs without errors most of the time, and a restart of the instance changes nothing: the error needs two triggers to fire within the same iteration.

## Cause

The generated code looks like this:

```js
var i, liste, timeout;

on({ id: [...], change: 'ne' }, async (obj) => {
    liste = $('state[id=*](functions=Licht)');
    for (var i_index in liste) {
        i = liste[i_index];
        if (getState(i).val) { ... await Name(i) ... }   // await: the handler yields here
    }
});

on({ id: 'presence.0.phone', change: 'ne' }, async (obj) => {
    liste = $('state[id=*](functions=Licht)');
    for (var i_index in liste) {
        i = liste[i_index];                               // overwrites i of the first handler
        ...
    }
});
```

While the first handler waits in `await Name(i)`, the second one runs its loop to the end and leaves `i` as the last element, or `undefined` after the loop. When the first handler resumes, its `i` is a foreign ID or `undefined`, and `getState(i)` fails. `liste` is shared as well.

- The `var` declaration of all variables comes from the Blockly core generator (`javascript_generator.ts`, "Declare all of the variables").
- The loop blocks assign the workspace variable (`controls_forEach`, `controls_for` in `loops.ts`); the index variable `i_index` is `var` too.
- The javascript adapter generates `on(..., async (obj) => {` for triggers and `async function` / `await` for procedures (`blocks_trigger.ts`, `blocks_procedures.ts`), so a handler can yield in the middle of a loop.

## What to do

- Give every trigger its own loop variable and its own list variable in Blockly (`i_lights`, `i_phones`). Variables with different names do not interfere.
- Keep `await` out of the loop body: collect the list first, then do the lookups (procedure calls, `getObject` conversions) after the loop, or make the procedure synchronous if it needs no waiting.
- Guard the access: `typeof i === 'string' && getState(i)?.val`. That also covers deleted states.
- In plain JavaScript the same code is safe with `for (const i of list)`: the variable is local to the handler.

## Sources

- https://github.com/RaspberryPiFoundation/blockly/blob/fa61c1f4d992c2f01a0ee8344cdf3162003f821d/packages/blockly/generators/javascript/javascript_generator.ts#L180-L183
- https://github.com/RaspberryPiFoundation/blockly/blob/fa61c1f4d992c2f01a0ee8344cdf3162003f821d/packages/blockly/generators/javascript/loops.ts#L180-L210
- https://github.com/ioBroker/ioBroker.javascript/blob/f345bd3464fde4f3d9f5a3d32bd499868a074c57/src-editor/src/Components/blockly-plugins/blocks/blocks_trigger.ts#L465
- https://github.com/ioBroker/ioBroker.javascript/blob/f345bd3464fde4f3d9f5a3d32bd499868a074c57/src-editor/src/Components/blockly-plugins/blocks/blocks_procedures.ts#L220-L238
- https://github.com/ioBroker/ioBroker.javascript/blob/f345bd3464fde4f3d9f5a3d32bd499868a074c57/src-editor/package.json#L29
