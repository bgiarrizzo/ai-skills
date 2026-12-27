"""Lists the files of a folder whose content is in no git repository. Only reads.

Usage: python3 -I unsaved.py <folder> <folder holding the repositories>
"""

import os
import subprocess
import sys

# Build output: large, and never written by hand.
SKIPPED = {
    "Build",
    "CompilationCache.noindex",
    "DerivedData",
    "Index.noindex",
    "ModuleCache.noindex",
    "SourcePackages",
    "build",
    "deps",
    "incremental",
    ".fingerprint",
    "node_modules",
}
SKIPPED_SUFFIXES = (".app", ".xcresult", ".xctest")
MAX_BYTES = 5_000_000


def git(*arguments, stdin=None):
    """Returns the lines that a git command prints."""
    result = subprocess.run(
        ["git", *arguments], input=stdin, capture_output=True, text=True, check=True
    )
    return result.stdout.splitlines()


def known_objects(root):
    """Returns the identifiers of every object in the repositories directly under root."""
    known = set()
    for entry in os.scandir(root):
        if os.path.isdir(os.path.join(entry.path, ".git")):
            known.update(
                git(
                    "-C",
                    entry.path,
                    "cat-file",
                    "--batch-all-objects",
                    "--batch-check=%(objectname)",
                )
            )
    return known


def files(folder):
    """Yields the files that may have been written by hand."""
    for path, folders, names in os.walk(folder):
        folders[:] = [
            name
            for name in folders
            if name not in SKIPPED and not name.endswith(SKIPPED_SUFFIXES)
        ]
        for name in names:
            file = os.path.join(path, name)
            if os.path.isfile(file) and not os.path.islink(file) and "\n" not in file:
                yield file


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    folder, root = (
        os.path.abspath(os.path.expanduser(argument)) for argument in sys.argv[1:]
    )
    if not os.path.isdir(folder):
        sys.exit(f"No such folder: {folder}")
    known = known_objects(root)
    if not known:
        sys.exit(f"No git repository directly under {root}")

    found = list(files(folder))
    small = [file for file in found if os.path.getsize(file) <= MAX_BYTES]
    hashes = (
        git("hash-object", "--no-filters", "--stdin-paths", stdin="\n".join(small))
        if small
        else []
    )
    unsaved = [
        file
        for file, identifier in zip(small, hashes, strict=True)
        if identifier not in known
    ]
    for file in unsaved:
        print(os.path.relpath(file, folder))
    for file in set(found) - set(small):
        print(f"{os.path.relpath(file, folder)} (large, not compared)")
    print(
        f"{len(found)} files checked, {len(unsaved)} in no repository", file=sys.stderr
    )


if __name__ == "__main__":
    main()
