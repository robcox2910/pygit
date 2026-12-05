---
title: "Repository: the folder that holds it all"
description: "What is inside the .pygit folder: objects, branch pointers, HEAD and the staging area, plus the pygit terminal command."
---

# Repository

## The Diary Itself

Blobs are photos. Trees are tables of contents. Commits are diary
entries. The **repository** is the diary itself -- the folder that
holds everything.

When you run `pygit init` (or `Repository.init` from Python), it
creates a `.pygit` folder:

```
my-project/
├── .pygit/
│   ├── objects/       ← all blobs, trees, and commits
│   ├── refs/
│   │   └── heads/     ← branch pointers
│   ├── HEAD           ← which branch you're on
│   └── index          ← the staging area
├── readme.txt
└── src/
    └── main.py
```

## The Key Parts

| File/Folder | What It Does | Analogy |
|-------------|-------------|---------|
| `objects/` | Stores all blobs, trees, and commits | The photo album |
| `refs/heads/` | Branch pointers (name → commit hash) | Bookmarks |
| `HEAD` | Points to the current branch | "You are here" |
| `index` | The staging area | Shopping cart |

## Using PyGit

```python
from pathlib import Path

from pygit.repository import Repository

# Make a project folder with two files in it.
project = Path("my-project")
(project / "src").mkdir(parents=True)
(project / "readme.txt").write_text("My project\n")
(project / "src" / "main.py").write_text("print('hi')\n")

# Create a new repository in that folder.
repo = Repository.init(project)

# Add files to the staging area. Paths are relative to the project folder.
repo.add("readme.txt")
repo.add("src/main.py")

# Create a commit.
repo.commit("Initial commit", author="Alice")

# View the log, newest first.
for entry in repo.log():
    print(f"{entry.commit_hash[:8]} {entry.message}")
```

This prints one line, like `4689369c Initial commit`. Your hash will be
different, because the commit includes the time it was made.

## From the Terminal

PyGit also comes with a `pygit` command, so you can try it without
writing any Python. Here it is in a new, empty folder:

```
$ pygit init
Initialized empty pygit repository in /tmp/clitest
$ echo "Hello, world!" > hello.txt
$ pygit add hello.txt
Staged hello.txt (af5626b4)
$ pygit status
Staged files:
  hello.txt
$ pygit commit -m "Add greeting" --author Alice
[main d61719bc] Add greeting
$ pygit log
commit d61719bc7777283a51142e429f3ca5daad112e1d
Author: Alice
Date:   2026-12-05T18:05:38.116337+00:00

    Add greeting

```

`pygit --help` lists every command. The commit hash and date will be
different on your computer. On a Mac or Linux the file hash
(`af5626b4`) will match, because `echo` writes the same bytes there:
the text and a new line.

## What We Test

- `init` creates the `.pygit` directory structure.
- The HEAD file starts pointing to `main`.
- Objects are stored and retrieved correctly.
- The repository tracks the current branch.

## What's Next

Before committing, you need to choose *which* changes to include.
Head to [Staging](staging.md).
