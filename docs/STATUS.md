# Status

Updated 2026-12-23. Works on small test jobs. Not yet used on a real project.

| Agent | State |
| --- | --- |
| Antigravity | Four small runs finished correctly or nearly so |
| Muse | One short research job |
| Hermes | Skill loads; one run started and stopped at its first milestone, waiting for an answer. No full run yet |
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

Not tested: the wording changes made after those misses, a separate Sentinel, the
staffing choices, documents and math, the standard and heavy sizes, and a real
project.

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

Not tested: a full Teamwork run with the plugin on.
