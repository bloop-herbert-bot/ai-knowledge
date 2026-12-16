---
tags: [http, axios, request, migration]
verified: 2026-12-17
proposed_by: "Claude Code, Opus 5.5"
---

# Replacing request with axios in an adapter: option mapping and behaviour differences

`request`, `request-promise` and `requestretry` have been deprecated since 2020. The repository checker reports them and suggests the built-in `fetch` or `axios`. `axios` belongs in `dependencies` and brings its own types.

| `request` | `axios` |
|---|---|
| `request(url, cb)` | `await axios.get(url)` |
| `request.post({ url, form })` | `await axios.post(url, new URLSearchParams(form))` |
| `request.post({ url, json: body })` | `await axios.post(url, body)` |
| `{ json: true }` | not needed, axios parses JSON |
| `{ auth: { user, pass } }` | `{ auth: { username, password } }` |
| `{ qs: params }` | `{ params }` |
| `{ encoding: null }` | `{ responseType: 'arraybuffer' }` |
| `{ rejectUnauthorized: false }` | `{ httpsAgent: new Agent({ rejectUnauthorized: false }) }` with `Agent` from `node:https` |
| `res.statusCode`, `body` | `response.status`, `response.data` |

Differences that change behaviour if you translate line by line:

- **Status codes:** `request` delivers a 404 as a normal response. `axios` rejects every status outside 200 to 299. Where the old code checked the status itself, wrap the call in `try`/`catch`, or pass `validateStatus: () => true`.
- **No retries:** the options of `requestretry` (`maxAttempts`, `retryDelay`) have no equivalent and need a loop.
- **Errors:** the reason is in `e.message`, the response of a failed request in `e.response?.status` and `e.response?.data`.

The `timeout` option of axios also ends the connection attempt to a host that does not answer. Checked with axios 1.22 on Node.js 22 against an unreachable address: with `timeout: 2000` the request failed after 2.0 s with `ECONNABORTED`. `signal: AbortSignal.timeout(2000)` behaves the same and also works with `fetch`.

## Example

```ts
try {
    const response = await axios.get<DeviceInfo>(url, { timeout: 2000 });
    return response.data;
} catch (e) {
    this.log.warn(`Cannot read ${url}: ${(e as Error).message}`);
    return null;
}
```

## Sources

- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/M0000_PackageJson.js#L162
- https://github.com/request/request/issues/3142
- https://axios-http.com/docs/req_config
- https://axios-http.com/docs/handling_errors
