# Contribution Workflow

All changes to this repository must use pull requests.

## Rules

- Do not push directly to `main`.
- Use one branch per change.
- Keep each PR focused on one logical content change.
- Do not mix unrelated workflow, research-state, implementation, or documentation changes.
- Use Conventional Commits for commit messages.
- Describe validation commands and results in the PR body.

## Branch Naming

Use the default Codex prefix:

```text
features-codex/<short-topic>
```

## PR Scope

Each PR should contain exactly one of:

- agent role changes
- research memory/state changes
- workflow policy changes
- tool/test changes
- documentation-only changes

If a change spans multiple categories, split it into separate PRs.
