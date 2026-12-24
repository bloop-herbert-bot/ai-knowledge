---
tags: [javascript, getstate, setstate, trigger, subscribe, race]
applies_to: "javascript >= 5.3.0, option 'Do not subscribe all states on start' off"
verified: 2026-12-24
proposed_by: "bloop16 (Claude Code, Fable 5.1)"
---

# getState in a script returns your own setState at once, also in other scripts and before the ack

In the default mode of the javascript adapter (the option "Do not subscribe all states on start" is off) `getState(id)` does not read the state cache of the adapter first. It reads `interimStateValues`: the value that any script of this instance passed to `setState()` and that has not come back from the states database yet. So right after `setState('x', 5)` a `getState('x').val` is `5`, in the same script and in every other script of the instance, although the database has not confirmed the write and `ack` is still `false`.

This is intended: a script can process the value it has just written in the same tick. But it has two consequences that are easy to miss.

## Handlers see each other's writes in the same event

When several `on()` handlers react to the same state, the adapter calls them one after the other in the order in which the subscriptions were created, exact IDs first, then wildcard and regex patterns. A handler that runs later in that order already sees the values an earlier handler wrote with `setState()`. A script restart moves its subscriptions to the end of the order. The result of "count the lamps that are on, then decide" therefore depends on which script was started last, and a test that writes the derived value with a delay does not show it.

- Do not evaluate a derived value (a counter, a sum, a flag written by another script) inside the trigger that also caused it. Check it a moment later with `setTimeout()`, or react to the derived state itself.
- When you simulate scripts, run both orders of the handlers.

## The interim value is forgotten with the next change from outside

`onStateChange` deletes the remembered value as soon as any update of that ID arrives, also the echo of the own write. Until then `getState()` returns the interim object, whose `ts` and `ack` are the ones the script set, not the ones the database assigned. `setStateChanged()` compares the new value with the interim value first and does not write when nothing but `ts` differs. If the write fails, the interim value is deleted again, and `getState()` falls back to the old cached value.

With the option "Do not subscribe all states on start" switched on there is no interim value: `getState()` needs a callback or `getStateAsync()` and always asks the database.

## Example

```js
// script A, subscribed first
on({ id: 'hm-rpc.0.LAMP.1.STATE', change: 'ne' }, () => {
    setState('0_userdata.0.lampsOn', countLamps()); // interim value is set here
});

// script B, subscribed later: sees the new counter in the same event
on({ id: 'hm-rpc.0.LAMP.1.STATE', change: 'ne' }, () => {
    const n = getState('0_userdata.0.lampsOn').val; // already includes LAMP.1
});

// robust: let the derived state trigger, or wait a moment
on({ id: '0_userdata.0.lampsOn', change: 'ne' }, obj => decide(obj.state.val));
```

## Sources

- https://github.com/ioBroker/ioBroker.javascript/blob/f345bd3464fde4f3d9f5a3d32bd499868a074c57/src/lib/sandbox.ts#L879-L885
- https://github.com/ioBroker/ioBroker.javascript/blob/f345bd3464fde4f3d9f5a3d32bd499868a074c57/src/lib/sandbox.ts#L904-L930
- https://github.com/ioBroker/ioBroker.javascript/blob/f345bd3464fde4f3d9f5a3d32bd499868a074c57/src/lib/sandbox.ts#L3519-L3521
- https://github.com/ioBroker/ioBroker.javascript/blob/f345bd3464fde4f3d9f5a3d32bd499868a074c57/src/lib/sandbox.ts#L2226-L2236
- https://github.com/ioBroker/ioBroker.javascript/blob/f345bd3464fde4f3d9f5a3d32bd499868a074c57/src/main.ts#L1179-L1182
- https://github.com/ioBroker/ioBroker.javascript/blob/f345bd3464fde4f3d9f5a3d32bd499868a074c57/src/main.ts#L1280-L1301
- https://github.com/ioBroker/ioBroker.javascript/blob/f345bd3464fde4f3d9f5a3d32bd499868a074c57/docs/en/javascript.md#L2262-L2275
