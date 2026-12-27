---
name: mac-disk-cleanup
description: "Use when freeing disk space on a Mac used for development: find what takes the most space, delete unused iOS simulators, and clear caches that rebuild themselves (Xcode DerivedData, Rust target folders, app caches, temporary folders of old Claude sessions). Also use when the disk is full or a build fails with \"No space left on device\"."
license: MIT
metadata:
    author: Bruno Giarrizzo
    version: "1.0"
---

# Mac disk cleanup

Free disk space without breaking running work or losing data: measure, check what is in use, delete what rebuilds
itself, and show the rest to the user.

> **Scope:** unused simulators and caches that rebuild themselves. Anything else is reported with its size, and
> deleted only if the user asks for it by name.

## 1. Measure

```bash
scripts/report.sh
```

The script only reads. It prints the free space, the largest known folders, each simulator with its last boot, and
the builds and tests in progress. Note the free space: the final report needs it.

Call `/bin/df` and `/usr/bin/du` by their full path in your own commands, because a shell alias or a tool such as
`duf` can replace them.

## 2. Find what is in use

Several projects and Claude sessions may share the Mac. Before deleting anything:

- Read the full command of each running `xcodebuild`: its `-destination`, `-derivedDataPath`, and `-xctestrun` name
    the simulators and folders to leave alone.
- Look for simulator names in the `mise*.toml`, scripts, and docs of the projects.
- A simulator that is shut down is not unused: test runs boot and shut simulators down all day. Go by its last boot.
- Never stop a process or shut down a simulator to be able to delete something.

## 3. Delete what qualifies

Check each target again right before deleting it, because a test may have started since the report.

| Target | Delete when | Command |
| ------ | ----------- | ------- |
| Simulator | Not booted for several days, shut down, named by no project | `xcrun simctl delete <udid>` |
| Test clones | Shut down, no test in progress | `xcrun simctl --set ~/Library/Developer/XCTestDevices delete <udid>` |
| DerivedData folder | Not modified for a day, named by no running command | `rm -rf` on that folder |
| Rust `target/debug`, `target/llvm-cov-target` | Ignored by git, no `cargo` or `rustc` running | `rm -rf` on these two folders |
| App cache in `~/Library/Caches` | The app is not running | `rm -rf` on that folder |

- Look inside a simulator before deleting it. If an app holds data that does not come from tests or fixtures, ask.
- Keep `target/release`: a binary in it may be in use.
- Delete by explicit path or identifier, never with a wildcard on a parent folder.
- Leave the shared Swift package cache (`~/Library/Caches/org.swift.swiftpm`) alone: every project downloads it again.

## 4. Temporary folders of Claude sessions

`/private/tmp/claude-*/s/<id>/scratchpad` can hold tens of gigabytes of project copies and builds, but also work that
was never committed. Ask the user first, naming the folders and their size. Then, for each folder:

1. Check that no running process names it, and that nothing in it changed in the last day.
2. List the files that no repository knows:

    ```bash
    python3 -I scripts/unsaved.py <folder> ~/code/perso
    ```

3. Compare each source file listed with the version in its repository. A draft that a later commit replaced can go.
    Generated pages, logs, and screenshots can go too.
4. Delete the folder if nothing is left to save. Otherwise keep it, and tell the user what it contains.

## 5. Show, do not delete

Report these with their size, and let the user decide:

- Simulator runtimes (`xcrun simctl runtime list`): several gigabytes to download again.
- `iOS DeviceSupport` and `macOS DeviceSupport`: rebuilt only when that device is connected again.
- Xcode archives: they hold the symbols needed to read crash reports of published versions.
- Containers, volumes, and virtual machines.
- Personal files.
- A simulator in use that has grown. `simctl erase` would empty it, along with the data of its apps.

## 6. Report

Measure again with `/bin/df`, and tell the user:

- the free space before and after;
- what was deleted, and what it costs, such as a longer next build;
- what still takes the most space, with sizes.

Give the space gained from `df`, not from the sum of the folder sizes. Simulator clones share their blocks with the
original on APFS, so deleting 10 GB of clones may free almost nothing.
