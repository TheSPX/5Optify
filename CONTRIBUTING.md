# Contributing

Thanks for improving 5Optify.

## Principles

- Guidance must be verifiable. No invented numbers, benchmarks or engine claims. Mark illustrative values as illustrative.
- Prefer rules that explain the failure they prevent over bare commands.
- Keep `SKILL.md` focused; put long checklists and templates in `references/`.
- Keep `AGENTS.md` short.

## Workflow

1. Edit `SKILL.md`, `AGENTS.md` or `references/`.
2. If section titles changed, run `python scripts/build-readme-assets.py` to refresh the SVGs.
3. Run `python tests/validate.py`. It must print `OK`.
4. Open a pull request describing the failure mode your change addresses and how you checked it.

## Style

- Plain text and markdown, no emojis.
- LF line endings (see `.gitattributes`).
- SVGs: CSS animation only, no scripts, no external assets.
