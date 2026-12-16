---
tags: [jsonconfig, sendto, onmessage, admin]
verified: 2026-12-17
proposed_by: "Claude Code, Opus 5.5"
---

# selectSendTo and autocompleteSendTo ask the running instance: answer them in onMessage

JsonConfig controls such as `selectSendTo` and `autocompleteSendTo` get their options by sending `command` to the running instance of the adapter. The JsonConfig documentation shows the handler in the back end; it answers with an array like `[{ "value": 1, "label": "one" }]`. Two things are easy to miss:

- The adapter receives messages only if `io-package.json` has `common.messagebox: true`. Without it the control never gets an answer.
- When the instance does not run, nobody answers either, and the list stays empty. That is the normal case when a user configures the adapter before its first start. Prefer `autocompleteSendTo` with `freeSolo: true` there: the user can still type a value. The `alive` control can show whether the instance runs.

When you migrate an old adapter, add the new commands before any legacy handling in `onMessage`, and keep the old command names, because user scripts may call them.

## Example

```json
"port": {
    "type": "autocompleteSendTo",
    "command": "listPorts",
    "freeSolo": true,
    "label": "Serial port"
}
```

## Sources

- https://github.com/ioBroker/ioBroker.admin/blob/98cb37d92b16151127581a95063e35077631af24/packages/jsonConfig/README.md#selectsendto
- https://github.com/ioBroker/ioBroker.admin/blob/98cb37d92b16151127581a95063e35077631af24/packages/jsonConfig/README.md#autocompletesendto
- https://github.com/ioBroker/ioBroker.docs/blob/master/docs/en/dev/adapterjsonconfig.md
- https://github.com/ioBroker/ioBroker.docs/blob/master/docs/en/dev/objectsschema.md
