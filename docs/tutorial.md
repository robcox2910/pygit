---
title: "Build your own Git in Python, step by step"
description: "A hands-on tutorial: build a tiny Git in Python that fingerprints files with SHA-1, stores each one once, makes commits and walks the history backwards."
---

# Build your own Git, step by step

In this tutorial you'll write a tiny version of Git in about 85 lines of
plain Python. Nothing to install: just Python 3.10 or newer and a text
editor. The only library it uses is `hashlib`, which comes with Python.

By the end it will save snapshots of your files, keep every version
without storing the same thing twice, show you the history newest first,
and fetch a file back exactly as it was in an old commit. Your file
fingerprints will even match the ones real Git makes. PyGit, the full
project these docs describe, is the grown-up version of what you're about
to write.

Your tiny Git keeps everything in a hidden folder called `.tinygit`,
inside whichever folder you run it from, the same way real Git uses
`.git`. Make a new file called `tiny_git.py` and build it up as you go.

## Step 1: Give Every File a Fingerprint

Git files everything it stores under a fingerprint worked out from the
content itself, using a hash function called SHA-1. The same content
always gets the same 40-character fingerprint. Change a single letter
and you get a completely different one.

Before taking the fingerprint, Git sticks a small label on the front: the
kind of object (`blob` is Git's word for a file's content), a space, the
size in bytes, and then a zero byte. That's the recipe below, and it's
exactly the one real Git uses for files. (`shutil` is only used by the
demo at the end, to clear away earlier runs.)

```python
import hashlib
import shutil
from pathlib import Path

REPO = Path(".tinygit")


def fingerprint(kind, data):
    """Work out Git's SHA-1 fingerprint: a label, a zero byte, then the data."""
    label = f"{kind} {len(data)}\0".encode()
    return hashlib.sha1(label + data).hexdigest()
```

Try it:

```python
print(fingerprint("blob", b"Hello, world!\n"))
```

```text
af5626b4a114abcb82d63db7c8082c3c4756e51b
```

If you have Git installed, ask it for the fingerprint of the same text.
(`echo` adds the newline at the end for you.)

```text
$ echo "Hello, world!" | git hash-object --stdin
af5626b4a114abcb82d63db7c8082c3c4756e51b
```

Same fingerprint, character for character. Your tiny Git and real Git
agree.

## Step 2: Store Each Thing Only Once

Now save objects in the `.tinygit/objects` folder, using the fingerprint
as the file name. Like real Git, the first two characters become a
folder name and the other 38 become the file name, which stops any one
folder getting too crowded.

Because the name comes from the content, two files with the same content
get the same name. So if the object is already there, there's nothing to
do:

```python
def store(kind, data):
    """Save an object under its fingerprint, unless it's already there."""
    name = fingerprint(kind, data)
    path = REPO / "objects" / name[:2] / name[2:]
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return name


def read_object(name):
    """Fetch an object's bytes back by its fingerprint."""
    return (REPO / "objects" / name[:2] / name[2:]).read_bytes()
```

Store the same line twice:

```python
print(store("blob", b"Roses are red\n"))
print(store("blob", b"Roses are red\n"))
```

```text
b34cadf9946f7ed02a9b85aebcb215e3161f1b7f
b34cadf9946f7ed02a9b85aebcb215e3161f1b7f
```

Both calls hand back the same name, and there's only one file in
`.tinygit/objects`. Real Git also squashes each object with zlib before
saving it, to take up less space. Yours keeps them as plain files, so you
can open them and have a look.

## Step 3: Make a Commit

A commit is a snapshot of your files plus a note saying which commit
came before it, called its parent. It takes three kinds of object:

- a blob for each file's content,
- a tree, which is a list of file names and the blob each one points to,
- and the commit itself, which points at the tree and at its parent.

The very first commit has no parent. After that, the newest commit's
fingerprint lives in a file called `HEAD`, so the next commit knows what
came before it:

```python
def commit(paths, message):
    """Snapshot some files and record the snapshot as a new commit."""
    lines = [f"{store('blob', Path(path).read_bytes())} {path}" for path in sorted(paths)]
    snapshot = store("tree", "\n".join(lines).encode())
    text = f"tree {snapshot}\n"
    head = REPO / "HEAD"
    if head.exists():
        text += f"parent {head.read_text()}\n"
    name = store("commit", f"{text}\n{message}\n".encode())
    head.write_text(name)
    return name
```

The names are sorted so the same files always make the same tree. A
commit ends up as a few lines of text. Once you've run the demo at the
end of this page, the second commit in `.tinygit` looks like this:

```text
tree 1167a13e5c6b7b893cceab838635155fe828e1e5
parent 040d4924c8a4472efe356775febc9c5f6567478e

Add a second line
```

Real Git writes its trees in a binary format, with a file mode for each
entry, and adds an author, a committer and the date and time to every
commit. Yours leaves those out, which keeps it short and means your
commit fingerprints come out the same every time you run it. It also means they won't match real
Git's commit fingerprints, only its blob ones.

## Step 4: Walk the History Backwards

Each commit only knows its parent, and that's enough. Start at `HEAD`,
print the commit, hop to its parent, and keep going until you reach the
first commit, which has no parent. That's what `git log` does too.

```python
def read_commit(name):
    """Split a commit into its header lines and its message."""
    header, _, message = read_object(name).decode().partition("\n\n")
    fields = dict(line.split(" ", 1) for line in header.splitlines())
    return fields, message.strip()


def log():
    """Print every commit, newest first, by following the parent links."""
    head = REPO / "HEAD"
    name = head.read_text() if head.exists() else None
    while name:
        fields, message = read_commit(name)
        print(name[:7], message)
        name = fields.get("parent")
```

`read_commit` splits the commit at the blank line: the lines above it
become a small dictionary (`tree` and maybe `parent`), and the rest is
the message. The log prints just the first 7 characters of each
fingerprint, like `git log --oneline`, because that's nearly always
enough to tell commits apart.

## Step 5: Travel Back in Time

The point of all this is getting old versions back. Read the commit,
follow it to its tree, find the file's name in the tree, then follow
that to the blob:

```python
def file_at(commit_name, path):
    """Return a file's content as it was in an old commit."""
    fields, _ = read_commit(commit_name)
    for line in read_object(fields["tree"]).decode().splitlines():
        blob, name = line.split(" ", 1)
        if name == path:
            return read_object(blob).decode()
    return None
```

However many times you change the file afterwards, the old blob is still
sitting in `.tinygit/objects`, untouched.

## The Whole Program

Here's everything together, with a demo at the bottom that writes a poem
in three commits, counts the objects, prints the log and then fetches the
poem as it was in the first commit. Save it as `tiny_git.py` and run
`python tiny_git.py` in an empty folder (it writes `poem.txt`, `copy.txt`
and the `.tinygit` folder there):

<!-- tutorial:program:start -->
```python
import hashlib
import shutil
from pathlib import Path

REPO = Path(".tinygit")


def fingerprint(kind, data):
    """Work out Git's SHA-1 fingerprint: a label, a zero byte, then the data."""
    label = f"{kind} {len(data)}\0".encode()
    return hashlib.sha1(label + data).hexdigest()


def store(kind, data):
    """Save an object under its fingerprint, unless it's already there."""
    name = fingerprint(kind, data)
    path = REPO / "objects" / name[:2] / name[2:]
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return name


def read_object(name):
    """Fetch an object's bytes back by its fingerprint."""
    return (REPO / "objects" / name[:2] / name[2:]).read_bytes()


def commit(paths, message):
    """Snapshot some files and record the snapshot as a new commit."""
    lines = [f"{store('blob', Path(path).read_bytes())} {path}" for path in sorted(paths)]
    snapshot = store("tree", "\n".join(lines).encode())
    text = f"tree {snapshot}\n"
    head = REPO / "HEAD"
    if head.exists():
        text += f"parent {head.read_text()}\n"
    name = store("commit", f"{text}\n{message}\n".encode())
    head.write_text(name)
    return name


def read_commit(name):
    """Split a commit into its header lines and its message."""
    header, _, message = read_object(name).decode().partition("\n\n")
    fields = dict(line.split(" ", 1) for line in header.splitlines())
    return fields, message.strip()


def log():
    """Print every commit, newest first, by following the parent links."""
    head = REPO / "HEAD"
    name = head.read_text() if head.exists() else None
    while name:
        fields, message = read_commit(name)
        print(name[:7], message)
        name = fields.get("parent")


def file_at(commit_name, path):
    """Return a file's content as it was in an old commit."""
    fields, _ = read_commit(commit_name)
    for line in read_object(fields["tree"]).decode().splitlines():
        blob, name = line.split(" ", 1)
        if name == path:
            return read_object(blob).decode()
    return None


if __name__ == "__main__":
    shutil.rmtree(REPO, ignore_errors=True)

    Path("poem.txt").write_bytes(b"Roses are red\n")
    Path("copy.txt").write_bytes(b"Roses are red\n")
    first = commit(["poem.txt", "copy.txt"], "Start a poem")

    Path("poem.txt").write_bytes(b"Roses are red\nViolets are blue\n")
    commit(["poem.txt", "copy.txt"], "Add a second line")

    Path("poem.txt").write_bytes(b"Roses are red\nViolets are blue\nGit keeps every version\nSo I can too\n")
    commit(["poem.txt", "copy.txt"], "Finish the poem")

    objects = [path for path in (REPO / "objects").rglob("*") if path.is_file()]
    print(len(objects), "objects for 3 commits of 2 files")
    log()
    print("poem.txt in the first commit:", file_at(first, "poem.txt"), end="")
```
<!-- tutorial:program:end -->

<!-- tutorial:output:start -->
```text
9 objects for 3 commits of 2 files
e901916 Finish the poem
4168e06 Add a second line
040d492 Start a poem
poem.txt in the first commit: Roses are red
```
<!-- tutorial:output:end -->

Three commits of two files means six file snapshots, yet there are only
9 objects in total: 3 commits, 3 trees and just 3 blobs. `copy.txt`
never changed and starts off the same as `poem.txt`, so all four of
those snapshots share one blob. And the first commit still remembers
the one-line poem, even though `poem.txt` on disk now has four lines.

Run it again and you'll get exactly the same fingerprints, because
nothing in a commit depends on the time.

## Make It Better

Your tiny Git works, but real Git does a lot more. PyGit, the full
project these docs describe, shows several of the next steps:

- Keep folders inside folders. Your tree is one flat list of names, but
  a real tree can hold other trees, one for each subfolder. See
  [trees](concepts/trees.md).
- Say who and when. A real commit records an author and a date as well
  as a message. See [commits](concepts/commits.md).
- Have more than one line of history. A branch is just a small file
  holding a commit's fingerprint, and `HEAD` says which branch you're
  on. See [branches](concepts/branches.md).
- Choose what goes in a commit. Instead of passing a list of files, add
  them one at a time to a staging area, like a shopping cart. See
  [staging](concepts/staging.md).
- See what changed. Compare two versions of a file line by line and mark
  lines that were added or removed. See [diff](concepts/diff.md).
- Find out more about the labels. [Hashing](concepts/hashing.md)
  explains why a blob and a tree can never get mixed up.

Or install PyGit and compare it with yours: `pip install fromscratch-pygit`.

<!-- series:next-tutorial:start -->
## What's Next

Want to go deeper? The [PyGit docs](index.md) explain every idea from this tutorial in more detail and show what the full project can do.

Next tutorial: [PySearch](https://robcox2910.github.io/pysearch/tutorial/): you'll build a search engine that cuts pages into words, files them in an index and puts the best match first.

Or pick any other tutorial from the [Build It Yourself](https://robcox2910.github.io/tutorials/) page. Each one stands on its own, so you can start wherever you like.
<!-- series:next-tutorial:end -->
