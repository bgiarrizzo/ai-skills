#!/bin/bash
# Prints what takes disk space on a development Mac. Only reads, never deletes.
# Usage: report.sh [folder holding the repositories, ~/code by default]

set -u
code="${1:-${HOME}/code}"
developer="${HOME}/Library/Developer"

# Prints the size of each existing path given, largest first, from 300 MB up.
sizes() {
    /usr/bin/du -xsk "$@" 2>/dev/null | sort -rn |
        awk -F '\t' '$1 > 300000 { printf "%7.1f GB  %s\n", $1 / 1048576, $2 }'
}

results=$(mktemp -d)
trap 'rm -rf "${results}"' EXIT

xcode() {
    echo "== Xcode and simulators"
    sizes "${developer}"/CoreSimulator/Devices "${developer}"/XCTestDevices "${developer}"/Toolchains \
        "${developer}"/Xcode/*
}

derived_data() {
    echo "== DerivedData, by folder"
    sizes "${developer}"/Xcode/DerivedData/*
}

rust() {
    echo "== Rust target folders"
    find "${code}" -maxdepth 4 -type d -name target -prune -print0 2>/dev/null |
        while IFS= read -r -d '' target; do
            [[ -f "${target}/CACHEDIR.TAG" ]] && sizes "${target}"/*
        done
}

caches() {
    echo "== Caches and application data"
    sizes "${HOME}"/Library/Caches/* "${HOME}"/.cache/* "${HOME}"/Library/Containers/* \
        "${HOME}/Library/Application Support"/* "${HOME}"/.local/share/*
}

sessions() {
    echo "== Temporary folders of Claude sessions"
    sizes /private/tmp/claude-*/s/*
}

personal() {
    echo "== Home folder, without Library"
    local folders=()
    for folder in "${HOME}"/*; do
        [[ "${folder}" == "${HOME}/Library" ]] || folders+=("${folder}")
    done
    sizes "${folders[@]}"
}

simulators() {
    echo "== Simulators: size, last boot, state (1 shut down, 3 booted), name, identifier"
    for device in "${developer}"/CoreSimulator/Devices/*/ "${developer}"/XCTestDevices/*/; do
        plist="${device}device.plist"
        [[ -f "${plist}" ]] || continue
        size=$(/usr/bin/du -xsk "${device}" 2>/dev/null | cut -f1)
        boot=$(/usr/bin/stat -f %Sm -t '%Y-%m-%d %H:%M' "${device}data/var/run/launchd_bootstrap.plist" 2>/dev/null)
        name=$(/usr/libexec/PlistBuddy -c 'Print :name' "${plist}")
        state=$(/usr/libexec/PlistBuddy -c 'Print :state' "${plist}")
        printf '%6d MB  %-16s  %s  %s  %s\n' "$((size / 1024))" "${boot:-never}" "${state}" "${name}" "$(basename "${device}")"
    done
    xcrun simctl runtime list
}

echo "== Free space"
/bin/df -h /System/Volumes/Data

# Measured side by side, because each section can take a minute on a full disk.
sections=(xcode derived_data rust caches sessions personal simulators)
for section in "${sections[@]}"; do
    "${section}" >"${results}/${section}" &
done
wait
for section in "${sections[@]}"; do
    cat "${results}/${section}"
done

echo "== Builds and tests in progress"
pids=$(pgrep -x 'xcodebuild|swift-build|cargo|rustc' | paste -sd , -)
if [[ -n "${pids}" ]]; then ps -o pid,etime,command -ww -p "${pids}"; else echo "none"; fi
