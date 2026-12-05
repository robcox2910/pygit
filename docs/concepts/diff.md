---
title: "Diff: spotting the differences"
description: "How a diff compares two versions of a text line by line and marks the lines that were added or removed."
---

# Diff

## Spot the Difference

Remember those "spot the difference" puzzles where you compare two
pictures and circle what changed? That's what `diff` does for text
files.

```
Old version:              New version:
  Line 1: Hello             Line 1: Hello
  Line 2: World             Line 2: World!    ← changed
                             Line 3: Bye       ← added
```

The diff shows exactly what was added, removed, or changed:

```diff
  Hello
- World
+ World!
+ Bye
```

Lines starting with `-` were removed. Lines starting with `+` were
added. Unchanged lines get a two-space (`  `) prefix, so every line
lines up neatly.

A changed line shows up as the old line removed and the new line added.
That's why `World` appears twice above.

PyGit's diff is deliberately simple. It walks down both texts once,
from top to bottom. Real diff tools use cleverer methods that look for the
smallest set of changes, so on big files they can give a neater answer.

## Why Diffs Matter

In real Git, diffs tell you:

- **What changed** between two versions of a file
- **What's staged** -- differences between working directory and index
- **What a commit did** -- differences between a commit and its parent

PyGit's diff does the first one: you give it two pieces of text and it
compares them. Hooking it up to staging and commits is a good exercise.

## Diff in PyGit

```python
from pygit.diff import diff_lines, format_diff

old = "Hello\nWorld"
new = "Hello\nWorld!\nBye"

changes = diff_lines(old, new)
print(format_diff(changes))
#   Hello
# - World
# + World!
# + Bye
```

## What We Test

- Added lines show with `+` prefix.
- Removed lines show with `-` prefix.
- Unchanged lines show with a two-space prefix.
- Identical files produce a diff where every line is unchanged.

## What's Next

You've learned all the core concepts. The last piece is **branches**
-- parallel timelines for your project. Head to [Branches](branches.md).
