---
title: "Staging: choosing what goes into a commit"
description: "How the staging area, or index, works like a shopping cart so you choose exactly which changes go into the next commit."
---

# Staging

## The Shopping Cart

When you're shopping online, you don't buy everything the moment you
click on it. You add things to your **cart** first, then check out
when you're ready.

Git's **staging area** (also called the **index**) works the same way.
You `add` files to the staging area, picking exactly which changes
you want in your next commit. Then you `commit` to make it permanent.

```
Working directory          Staging area          Repository
(your files)               (the cart)            (the diary)

readme.txt  ──add──→  readme.txt  ──commit──→  Commit 1
main.py     ──add──→  main.py                  tree: ...
notes.txt   (not added -- stays out)            message: "Init"
```

## Why Not Just Commit Everything?

Sometimes you've changed 10 files but only 3 of those changes are
related. The staging area lets you commit the 3 related changes as
one commit and save the rest for later. This keeps your history
clean and meaningful.

## Staging in PyGit

```python
from pathlib import Path

from pygit.repository import Repository

# A project with two files. We only want to commit one of them.
project = Path("my-project")
project.mkdir()
(project / "readme.txt").write_text("My project\n")
(project / "notes.txt").write_text("Secret ideas\n")

repo = Repository.init(project)

# Stage one file for the next commit.
repo.add("readme.txt")

# Check what's staged: each file name with the hash of its blob.
print(repo.status())
# {'readme.txt': '74e5e69c997c41f929bd6347da7f39ce9d81174b'}

# Commit, and the cart is empty again.
repo.commit("Add readme")
print(repo.status())
# {}
```

`notes.txt` was never added, so it isn't in the commit.

## What We Test

- Adding a file puts it in the staging area.
- A commit keeps every file from the commit before it, plus the staged
  changes (a commit is a full snapshot).
- The staging area is cleared after a commit.
- Adding the same file twice updates the entry.

## What's Next

Once you've committed, you might want to see what changed between
two versions. Head to [Diff](diff.md).
