#! /usr/bin/env bash
set -euo pipefail

if [[ ${GITHUB_REF#refs/heads/} == main ]]
then
    echo "No need for a version check on main."
    exit 0
fi

changed_files=$("$(dirname "$BASH_SOURCE")/has-functional-changes.sh") || {
    echo "No need for a version or changelog update."
    exit 0
}

current_version=$(grep '^version =' pyproject.toml | cut -d '"' -f 2)

if [[ ! $current_version ]]
then
    echo "Error getting current version"
    exit 1
fi

has_changelog_entry() {
    if echo "$changed_files" | grep --quiet '^CHANGELOG\.md$'
    then
        return 0
    fi
    if echo "$changed_files" | grep --quiet -E '^changelog\.d/.+\.md$' && \
       echo "$changed_files" | grep -E '^changelog\.d/.+\.md$' | grep --quiet -v '^changelog\.d/README\.md$'
    then
        return 0
    fi
    return 1
}

if git rev-parse --verify --quiet "refs/tags/$current_version" > /dev/null
then
    # Batched release mode: version stays on the last released tag until a
    # release PR cuts the next version with scripts/cut_release.py.
    if ! has_changelog_entry
    then
        echo "No changelog entry found while functional changes were made."
        echo "Add a fragment in changelog.d/<issue>.md (or update CHANGELOG.md for a release PR)."
        exit 2
    fi
    echo "Batched PR against tagged version $current_version with changelog fragment: OK."
    exit 0
fi

# Release / explicit version-bump PR: version is new, so CHANGELOG.md must be updated.
if ! echo "$changed_files" | grep --quiet '^CHANGELOG\.md$'
then
    echo "pyproject.toml version was bumped to $current_version, so CHANGELOG.md must be updated."
    exit 2
fi
echo "Release version $current_version with CHANGELOG.md update: OK."
