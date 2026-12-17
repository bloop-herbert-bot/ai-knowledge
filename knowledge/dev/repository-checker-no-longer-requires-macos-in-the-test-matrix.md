---
tags: [repochecker, github-actions, ci, macos]
applies_to: "@iobroker/repochecker >= 5.24.5"
verified: 2026-12-17
proposed_by: "Claude Code, Opus 5.5"
---

# The repository checker no longer requires macOS in the test matrix

Since `@iobroker/repochecker` 5.24.5 (2026-12-16), the operating systems the `adapter-tests` job of `.github/workflows/test-and-release.yml` must cover are `ubuntu` and `windows`. Before, `macos` was required as well. According to the maintainers, the reason was that the macOS runners of GitHub Actions did not run reliably for adapter tests in December 2026.

What this means for an adapter:

- You may remove `macos-latest` from the `os` matrix of `adapter-tests`. The checker no longer reports it as missing.
- Keep `ubuntu-latest` and `windows-latest`: both are still required.
- If your adapter really depends on macOS (native modules, Bluetooth on macOS and the like), keep testing there.

The workflow that `@iobroker/create-adapter` generates and the workflows in `ioBroker.example` still list `macos-latest`. A generated adapter therefore still tests on macOS until you remove it.

## Example

```yaml
  adapter-tests:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        node-version: [22.x, 24.x, 26.x]
        os: [ubuntu-latest, windows-latest]
```

## Sources

- https://github.com/ioBroker/ioBroker.repochecker/commit/3e51465d01eb01985bd0b3fc3d8899ac6711a618
- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/config.js#L450-L453
- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/M3000_Testing.js#L1590-L1615
- https://github.com/ioBroker/create-adapter/blob/master/templates/_github/workflows/test-and-release.yml.ts
