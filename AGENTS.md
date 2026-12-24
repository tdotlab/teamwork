# Teamwork

- The skill is in `skills/teamwork`. This is the original: `tdotlab/skills`
  copies it to `tools/teamwork` once a day. Don't edit it there.
- `README.md` covers purpose and install. `docs/STATUS.md` says what has been tested.
- `SKILL.md` holds the process and must stay free of host-specific tool names.
  Those go in `references/hosts.md`.
- Keep it short. Every line is read on every run, often by a cheap model.
- Never paste in text from Antigravity's built-in prompts, which Google marks
  confidential. Work from its public docs.
- Checkers must never be given the worker's report. That rule is the point.
- After changing the process, test with a planted fault, not only a clean job.
- `hermes-plugin/` has its own README and tests. If its fields change, update the
  Hermes part of `references/hosts.md` too.
- This repo is public. Keep notes about anyone's machines or accounts out of it.
