---
title: "Build your own Git in Python: how version control works"
description: "How Git works inside, built from scratch in Python: content hashing, blobs, trees, commits, branches, staging and diffs, explained simply."
---

# PyGit: Build Your Own Git in Python

Imagine you're writing a story. You finish Chapter 3 and it's great.
Then you rewrite Chapter 3 and... it's terrible. You wish you could
go back to the old version. But you saved over it. It's gone.

**Version control** is a time machine that prevents this. Every time
you save a snapshot (called a **commit**), it remembers exactly what
every file looked like at that moment. You can always go back.

## What You'll Learn

- How a hash gives every file a fingerprint worked out from its content.
- How Git stores each file's content once, as a blob, and lists folders as trees.
- How commits link together into a timeline you can walk backwards.
- How a staging area lets you choose what goes into the next commit.
- How a diff spots the lines that changed between two versions.
- How a branch is just a small file holding a commit's fingerprint.

## Where to Start

1. Build one yourself first: the [step-by-step tutorial](tutorial.md)
   has you write a tiny Git that makes commits and walks its history, in
   about 85 lines of plain Python.
2. Then read [Hashing](concepts/hashing.md) to learn how Git creates
   fingerprints for your files.
3. After that, follow the menu in order. Each page builds on the one
   before.

## Install

You need Python 3.14 or newer. Install PyGit with pip, Python's tool for
installing packages, which comes with Python:

```bash
pip install fromscratch-pygit
```

Then try it from Python (`from pygit.repository import Repository`) or
from the terminal with the `pygit` command (`pygit --help` lists what it
can do).

Or get the whole series at once with `pip install fromscratch-pystack`.
To read the code or run the tests, clone it from
[GitHub](https://github.com/robcox2910/pygit) and install
[uv](https://docs.astral.sh/uv/getting-started/installation/), then run
`uv sync --all-extras` and `uv run pytest`.

## Why Git?

Git is the version control system most programmers use today. GitHub,
where you probably found this project, is built on Git. Understanding how Git works inside is like understanding how a
car engine works -- you don't need to know it to drive, but knowing it
makes you a much better driver.

## How Does Git Actually Work?

Here's the secret: Git is surprisingly simple inside. It's built from
just a few building blocks:

### 1. Everything Gets a Fingerprint

When Git stores a file, it doesn't use the filename. Instead, it
calculates a **hash** -- a fingerprint worked out from the content.
It is a long string of digits and the letters a to f.
Two files with the same content always get the same fingerprint, even
if they have different names.

```
"Hello, world!" → 5dd01c177f5d...  (always the same)
"Hello, world?" → cc95fab63cae...  (different content = different fingerprint)
```

### 2. Three Types of Objects

Git stores everything as one of three types:

| Object | What It Is | Analogy |
|--------|-----------|---------|
| **Blob** | The content of a single file | A photo of one page |
| **Tree** | A list of files and their fingerprints | A table of contents |
| **Commit** | A snapshot with a message and a date | A diary entry |

### 3. Commits Form a Chain

Each commit points to the one before it, forming a chain:

```
Commit 3 → Commit 2 → Commit 1
"Add Ch.3"  "Fix typo"  "Start story"
```

You can walk backwards along the chain to see every version that
ever existed. That's your timeline.

### 4. Branches Are Just Labels

A **branch** is just a sticky note pointing to a commit. The `main`
branch points to the latest commit. When you create a new branch,
you're just putting a new sticky note on the same commit.

```
main ──→ Commit 3 → Commit 2 → Commit 1
          ↑
feature ──┘  (both point to the same commit... for now)
```

## Our Building Blocks

Read these pages in this order. Each one builds on the one before.

| Concept | Doc | What It Does |
|---------|-----|--------------|
| **Hashing** | [Hashing](concepts/hashing.md) | Calculate fingerprints for content |
| **Blobs** | [Blobs](concepts/blobs.md) | Store file contents by fingerprint |
| **Trees** | [Trees](concepts/trees.md) | Snapshot a directory structure |
| **Commits** | [Commits](concepts/commits.md) | Record a moment in history |
| **Repository** | [Repository](concepts/repository.md) | The `.pygit` folder that holds it all |
| **Staging** | [Staging](concepts/staging.md) | Choose which changes to include |
| **Diff** | [Diff](concepts/diff.md) | Spot the differences between versions |
| **Branches** | [Branches](concepts/branches.md) | Parallel timelines for your project |

This project is part of the [From scratch in Python](https://robcox2910.github.io/) series.
