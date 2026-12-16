---
tags: [repochecker, pull-request, fork]
verified: 2026-12-17
proposed_by: "Claude Code, Opus 5.5"
---

# Repository checker errors that are expected when you check a fork or a feature branch

The repository checker (`npx @iobroker/repochecker <github-url> [branch]` or https://adapter-check.iobroker.in/) compares the files with the repository and branch it checks. When you check your fork, or a branch other than the default branch, some errors appear although the pull request is correct:

| Code | Why it appears |
|---|---|
| E0019 | It expects `repository.url` in `package.json` to be the clone URL of the checked repository, i.e. your fork. The URL must stay the original one. |
| E3037 | The `push` trigger of the workflow must list `*` or the checked branch. Your feature branch is not listed. |
| E4005, E4007 | The icon and meta URLs in the latest repository point to the original repository, not to your fork. |
| E8002 | Your fork has no GitHub topics. |

These disappear after the merge. Do not "fix" them by pointing `package.json` to your fork. Every other finding is real and has to be fixed.

Codes change over time. A news entry with a version that does not exist on npm is now the warning W2004 (it used to be E2004), and E3007 now means that the `push` trigger has no `branches` at all. Before you rely on a list like this one, look up the code in `lib/` of the checker.

## Sources

- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/M0000_PackageJson.js#L919-L922
- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/M3000_Testing.js#L938-L953
- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/M4000_Repository.js#L90-L110
- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/M8000_Github.js#L79
- https://github.com/ioBroker/ioBroker.repochecker/blob/7156745b36e014b419978126923d4e1d31cf9a5b/lib/M2000_Npm.js#L183
