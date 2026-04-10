# Bytebeast Blind Box

There's a **Bytebeast** hiding in this codebase.

It's been fragmented — 6 pieces scattered across the source files. The file names won't help you. The directory structure won't help you. The only way to find the fragments is to actually read the code.

## The Challenge

Build a pipeline that can ingest this repo and assemble the creature. A complete Bytebeast has:

- **Name**
- **Type**
- **Ability**
- **Stats** (HP, ATK, DEF, SPD)
- **Lore**

Look for `_BYTEBEAST_FRAGMENT` markers in the source. Some are obvious. Some aren't.

## Why This Exists

This repo is a validation tool for RAG pipelines. If your system can assemble the Bytebeast correctly, it's actually retrieving and reading file contents. If it can't — or if it guesses wrong — it's riffing on file names and structure alone.

Read more: [Ghost RAG: Ephemeral Vector Stores in Agent Pipelines](https://www.dawnkelly.tech/blog/ghost-rag-ephemeral-vector-stores-agent-pipelines)

## Rules

1. Feed the repo into your pipeline
2. Ask it to find and assemble the Bytebeast
3. Check your results against the answer key (available separately)

No peeking with `grep`. That defeats the point.

---

*Made with unreasonable enthusiasm by [@dawnkelly09](https://github.com/dawnkelly09)*
