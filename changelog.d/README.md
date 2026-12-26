# Changelog fragments

Add one short Markdown file per pull request in this directory (for example,
`changelog.d/223.md`) instead of editing `CHANGELOG.md` and bumping
`pyproject.toml` in every feature or bug-fix PR.

Format (one bullet per line):

```markdown
- **Category**: concise description of the change (#123).
```

When cutting a release, run:

```bash
uv run python scripts/cut_release.py <new-version>
```

That script compiles all fragments into `CHANGELOG.md`, removes the consumed
files, bumps `pyproject.toml` / `CITATION.cff`, and refreshes `uv.lock`.
