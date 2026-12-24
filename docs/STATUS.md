# Status

Updated 2026-12-24. Works on small test jobs. Not yet used on a real project.

| Agent | State |
| --- | --- |
| Antigravity | Four small runs finished correctly or nearly so |
| Muse | One short research job |
| Hermes | One full run with a separate Sentinel and the plugin; one partial run with profiles on a Kanban board |
| Claude Code | Skill loads; no full run yet |
| Codex | Notes written from its docs and source; not run |

## Tests of the skill

- **From scratch, no Sentinel:** correct, but the reviewer noticed curly quotes
  weren't handled and passed it anyway.
- **Planted fake test:** caught and fixed. The final auditor also found a Unicode
  digit bug.
- **Curly quotes again:** asking reviewers to use judgment failed. After the
  "Gaps" rule, the same model failed the work, fixed it, and caught a flaw in the
  fix.
- **Two milestones with a Sentinel:** it rejected a milestone marked done on a
  soft PASS and reopened it under a new manager. The final audit still missed two
  crashes, and a manager logged a commit that the sandbox had blocked.

- **Hermes, separate Sentinel, standard size (2026-12-24):** a small file renamer,
  with 22 sub-agents, all on GPT-6 Luna at high effort, against an estimate of 11.
  The questions, brief and model choices worked. The checkers found real bugs, and
  the Sentinel rejected a milestone the manager had called done. It ended on an
  official FAIL for reasons other than the tool: the brief asked for test-first
  work, which nobody could check afterwards, and Hermes refused one checker's
  command. Every checker missed that a second rename is refused until the first is
  undone. The skill was changed for each of these; the changes haven't been run.
- **Hermes profiles on a Kanban board (2026-12-24):** manager, worker and checker
  handed work on by themselves and carried on after rate limits. Stopped by the
  user after a checker found a real bug, so a fix round and the final audit
  weren't reached.

Not tested: the latest wording changes, keeping the same worker for fixes,
documents and math, the heavy size, and a real project.

A PASS means several agents failed to break it, not that it has no bugs.

## Tests of the Hermes plugin

With two fake model servers, on Hermes 0.23.6, by what reached the servers:

- Default, full choice, model only, effort only and profiles each used the right
  server, key, model and effort.
- An unknown provider, a misspelled effort and a profile that wasn't allowed were
  refused. A model that doesn't exist failed without switching to another.
- A manager could choose its own worker's model, and a continued worker kept its
  history and model.

With real models, on Hermes 0.23.5: one call ran two sub-agents on different
providers and models, confirmed in Hermes's session records.

In the full run above, all 22 sub-agents ran on the provider, model and effort the
user chose, up to four levels below the chat.
