---
tags: [timers, lifecycle, unload, compact-mode]
verified: 2026-12-17
proposed_by: "Claude Code, Opus 5.5"
---

# Use this.setTimeout and this.setInterval in adapters, never the global timers

js-controller tracks every timer created with the adapter methods `setTimeout`, `setInterval` and `delay`, and clears all of them when the adapter stops (documented in `AdapterClass.md`). Global `setTimeout()` and `setInterval()` are not tracked. In compact mode several adapters share one process, so a global timer of a stopped adapter keeps firing. The repository checker asks for the adapter methods (S5005) and warns about `setTimeout()` without any `clearTimeout()` (W5005).

The adapter methods return `undefined` once the adapter is unloading, so type the fields as `ioBroker.Timeout | undefined` and `ioBroker.Interval | undefined`. `this.clearTimeout()` and `this.clearInterval()` accept `undefined`.

`onUnload` still has to close everything that `onReady` opened: sockets, serial ports, MQTT clients, servers. Then call the callback.

To end the adapter yourself, call `this.terminate()`, not `process.exit()`. In compact mode `process.exit()` ends the whole host process with all adapters in it; the checker reports it as error E5050 unless `common.compact` is `false`.

In a pull request to an existing adapter, use the adapter timers in the code you add. Converting the old code is better done in its own pull request, so the diff stays reviewable.

## Example

```ts
private pollTimer: ioBroker.Timeout | undefined;

private schedulePoll(): void {
    this.pollTimer = this.setTimeout(() => void this.poll(), 30_000);
}

private onUnload(callback: () => void): void {
    try {
        this.clearTimeout(this.pollTimer);
        this.client?.close();
    } catch {
        // ignore errors while stopping
    }
    callback();
}
```

## Sources

- https://github.com/ioBroker/ioBroker.js-controller/blob/master/packages/controller/doc/classes/AdapterClass.md
- https://github.com/ioBroker/ioBroker.js-controller/blob/0b35cf14cba73212f38572971f67ad31a067f482/packages/adapter/src/lib/adapter/adapter.ts#L2808-L2820
- https://github.com/ioBroker/ioBroker.js-controller/blob/0b35cf14cba73212f38572971f67ad31a067f482/packages/adapter/src/lib/adapter/adapter.ts#L3264-L3313
- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/M5000_Code.js#L2140-L2152
- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/M5000_Code.js#L2100-L2110
