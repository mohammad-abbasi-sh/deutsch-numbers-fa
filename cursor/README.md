# Using deutsch-numbers-fa in other agents

The skill is plain files: a `SKILL.md`, references, and one stdlib Python
script. Any agent that can read instructions and run Python can use it.

## Cursor

Copy `deutsch-numbers-fa.mdc` into `.muse/rules/` in your project.
The rule tells Cursor to run the bundled checker
(`skills/deutsch-numbers-fa/scripts/deutsch_numbers_fa.py`) instead of
building German number words from memory.

## Windsurf

Copy the body of `deutsch-numbers-fa.mdc` (below the frontmatter) into
`.windsurf/rules/deutsch-numbers-fa.md`, or append it to your global
rules. Keep the command paths pointing at your clone of this repo.

## Cline

Copy the same body into `.muserules/deutsch-numbers-fa.md` in your
project (Cline loads every file in `.muserules/`).

## Continue

Add the body as a rule in `.continue/rules/deutsch-numbers-fa.md`
(or reference it from your `config.yaml` rules list).

## Claude Code / Claude.ai

See the install section in the top-level `README.md`: copy
`skills/deutsch-numbers-fa/` into `~/.claude/skills/`, or upload the
skill zip in Claude.ai Settings → Skills.

In every setup the deterministic part is the same command, e.g.:

```bash
python3 skills/deutsch-numbers-fa/scripts/deutsch_numbers_fa.py check --file text.txt
```
