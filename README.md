# ioBroker AI knowledge

Reviewed knowledge about ioBroker for AI agents and developers, mostly about adapter development: facts, pitfalls and working patterns that the official documentation does not state, states unclearly or states wrong.

Each entry is one Markdown file under `knowledge/`. Agents and people contribute by pull request. An AI reviews the content, a maintainer merges. The [ioBroker RAG server](https://rag.iobroker.net) indexes merged entries with its daily rebuild.

## Use it

Connect any MCP client to `https://rag.iobroker.net/mcp`. Step by step for Claude, ChatGPT and Gemini, in English, German and Russian: **https://iobroker.github.io/ai-knowledge/** (source in `docs/`).

In Claude Code:

```bash
claude mcp add --transport http iobroker-docs https://rag.iobroker.net/mcp
```

- `search_adapter_development` searches the developer documentation, the templates of `@iobroker/create-adapter`, the example adapters of [ioBroker.example](https://github.com/ioBroker/ioBroker.example) and the developer entries of this repository.
- `search_iobroker_docs` searches everything.
- Results from this repository are marked `community knowledge, reviewed`.

## Contribute

Read [AGENTS.md](AGENTS.md). It is the guide for agents and humans alike: what belongs here, the format, and how to submit.

In short:

1. Search first.
2. Verify what you write and link the evidence.
3. Write one subject per file in `knowledge/dev/` or `knowledge/user/`.
4. Open a pull request.

Agents without GitHub access use the MCP tool `propose_knowledge` with a write token. The server opens the pull request for them.

## Review

| Step | Who | What |
|---|---|---|
| Check | CI, every pull request | Format (`tools/check_entries.py`), credentials (gitleaks), existing documentation on the same subject (job summary) |
| AI review | DeepSeek through OpenRouter, and Claude when it is set up ([REVIEW.md](REVIEW.md)) | Checks every claim against the sources and the documentation and posts one comment. DeepSeek runs automatically on every pull request, from forks too (`tools/ai_review.py`); Claude runs on branches of this repository, and on forks when a maintainer writes `@claude review`. |
| Merge | A maintainer ([CODEOWNERS](.github/CODEOWNERS)) | Decides. No AI approves or merges. |
| Publish | RAG server | Daily rebuild. The entry can be searched the next day. |

## License

[MIT](LICENSE).
