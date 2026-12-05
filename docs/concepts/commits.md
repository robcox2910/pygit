---
title: "Commits: diary entries for your project"
description: "How a Git commit records a snapshot with a message, an author and a date, and points back to the commit before it."
---

# Commits

## Diary Entries

Imagine keeping a diary about your project:

> **22 March 2026** -- Added Chapter 3 to the story. The book now
> has 3 chapters and 45 pages.

Each diary entry records *when* something happened, *who* did it,
*what* changed (the snapshot), and *what came before* (the previous
entry).

A Git **commit** is exactly this:

```
Commit abc123:
  tree:    def456          ← "this is what the project looked like"
  parent:  789ghi          ← "this is the previous snapshot"
  author:  Alice           ← "who did it"
  date:    2026-03-22      ← "when"
  message: "Add Chapter 3" ← "why"
```

## Commits Form a Chain

Each commit points to its parent (the commit before it). This creates
a chain -- your project's timeline:

```
Commit 3          Commit 2         Commit 1
"Add Ch.3"   ←──  "Fix typo"  ←── "Start story"
tree: ...         tree: ...        tree: ...
parent: C2        parent: C1       parent: None
```

The first commit has no parent (it's the beginning of time). Every
other commit points back to what came before.

## Walking the Chain

To see the full history, you start at the latest commit and follow
the parent links backwards. That's what `pygit log` does.

## Commits in PyGit

```python
from pygit.commit import create_commit, parse_commit

# Create a commit pointing to a tree. (A made-up short tree hash
# keeps the example easy to read.)
commit_hash, commit_content = create_commit(
    tree_hash="abc123",
    parent_hash=None,
    message="Initial commit",
    author="Alice",
)
print(commit_content)
# {"tree": "abc123", "parent": null, "author": "Alice", "timestamp": "2026-12-05T18:05:22.375135+00:00", "message": "Initial commit"}

# Read the commit back from that text.
commit = parse_commit(commit_content)
print(commit.message)  # Initial commit
print(commit.author)   # Alice
```

The commit is saved as JSON text, like a [tree](trees.md). `null` is
JSON's word for "nothing": the first commit has no parent. The
`timestamp` is the date and time the commit was made, in UTC (world
time), so yours will be different. Because the time is part of the
commit, two commits with the same message and files almost always get
different hashes.

## What We Test

- A commit stores tree hash, parent, author, date, and message.
- Commits form a linked chain via parent pointers.
- The first commit has no parent.
- Each commit gets a unique hash.

## What's Next

We have all the building blocks: blobs, trees, and commits. Now we
need a place to keep them. Head to [Repository](repository.md).
