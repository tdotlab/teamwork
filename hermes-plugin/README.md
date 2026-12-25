# any-model

A Hermes plugin that lets each `delegate_task` sub-agent name its own provider, model and reasoning effort. Written for Hermes 0.23.6; needs 0.22.5 or newer.

It adds four optional fields to a task. Hermes reserves the names `provider` and `model`, hence the prefix.

| Field | Meaning |
| --- | --- |
| `run_provider` | provider id, such as `openai-codex`; needs `run_model` |
| `run_model` | model id as that provider spells it; alone, it runs on the usual provider |
| `run_effort` | `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max` or `ultra` |
| `run_profile` | run as a Hermes profile, instead of the other three |

A task that sets none of them runs as it does without the plugin. A task that names a model never falls back to a different one.

## Turn it on

    hermes plugins install tdotlab/teamwork/hermes-plugin/any-model --enable
    hermes config set delegation.backend any_model

Then start a new session. Chats already open keep the old fields. To go back: `hermes config set delegation.backend default`.

Hermes normally hides provider and model names from the agent. This plugin hands that choice over, so an agent can put a sub-agent on anything you are logged in to, expensive models included. To limit it, in `config.yaml`:

    delegation:
      backends:
        any_model:
          providers: [openai-codex, openrouter]
          profiles: ["team-*"]

`providers` unset means any. `profiles` unset means none, because a profile brings its own logins and terminal access.

Add `always_choose: true` to refuse any task that doesn't set `run_profile`, or all three of `run_provider`, `run_model` and `run_effort`. Without it, whatever a task leaves out quietly comes from the usual route. Teamwork turns it on in the profiles it creates, so a manager can't forget to say what a worker runs as.

Only one delegation backend can be active, so this replaces `advanced-delegation` while it is on.

Two limits come from Hermes itself. One-shot runs (`hermes chat -q`) allow two sub-agents unless `delegation.oneshot_max_children` is raised, and can't continue a finished one. A background result names only one model for the whole batch; the model of each task is in `manifest.json` next to its live transcripts.

## Tests

With Hermes's own Python, and its `hermes-agent` folder on `PYTHONPATH`:

    python -B -m unittest discover -s tests
