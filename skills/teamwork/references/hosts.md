# Host notes

Find the agent you are running in. Tool names change between versions; if they
differ from these, trust the tools you actually have. If you can't tell whether
nesting works, start as managed: a manager that can't start agents replies
`NO-NESTING`.

"Sentinel" lists the choices to offer in section 1. "Progress" is what to put in
the manager's prompt for sending lines to the user's session. Where it says to use
the file, managers only update `progress.md`, and you read it when a result
arrives or the user asks.

## Claude Code

- **Managed.** Sub-agents can start their own, three layers deep by default. If
  `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` is 1, run flat.
- Use `general-purpose` for managers. A manager should run its sub-agents in the
  foreground where the `Agent` tool allows it, so it can't finish before they do.
- Start sub-agents with the `Agent` tool. Put independent ones in one message
  so they run in parallel. Results come back on their own; don't poll.
- `Explore` suits explorers. Use `general-purpose` for everyone else, because
  checkers must write files and run commands. Don't use `fork` for a checker:
  it inherits this conversation, which defeats the point.
- **Models:** set per agent with the `Agent` tool's `model` (`haiku`, `sonnet`,
  `opus`, `fable`) and `effort` (`low` to `max`; needs a recent version). Without
  them, a sub-agent uses the model of whoever started it, so a manager must pass
  them for its workers and checkers.
- Don't suggest a weaker model for checkers than for workers.
- **Sentinel:** all three choices. A separate one uses all three default layers,
  so it needs the limit at 3 or more.
- **Progress:** `SendMessage` with `to: "main"`. It may need loading with
  `ToolSearch` first. A message sent mid-run from a direct sub-agent arrived in a
  test (2026-12-23); from deeper down it is untested.

## Codex

The model you run on decides which sub-agent system you get. Look at the
parameters of your `spawn_agent` tool:

- **It has `fork_turns`: managed.** Sub-agents can start their own. **Pass
  `fork_turns: "none"` every time.** The default, `all`, hands over the whole
  conversation, so a checker would read the builder's reasoning.
- **It has `fork_context`: flat**, unless `agents.max_depth` in the config is 2 or
  more. Leave `fork_context` off, for the same reason.
- **Models:** pass `model` and `reasoning_effort` when you start each agent, if
  the tool shows them. Otherwise everything uses the parent's, or
  `agents.default_subagent_model` and `agents.default_subagent_reasoning_effort`.
- With `fork_turns`, the default may allow only three sub-agents to work at once,
  and a manager is one of them. Start checkers one or two at a time. If a start
  is refused for being at the limit, wait and retry; that is not a failed check.
  `agents.max_concurrent_threads_per_session` raises it, but leave that to the
  user.
- A manager calls `wait_agent` until every agent it started has finished. A
  timeout only means nothing has arrived yet.
- **Sentinel:** with `fork_turns`, all three, but a separate one and its manager
  use two of the three default places, so suggest this session instead.
- **Progress:** with `fork_turns`, `send_message` to the main thread, if the
  manager can see its name. It doesn't wake an idle session, so the line may only
  show at the next turn. Otherwise use the file.
- Sub-agents get the session's sandbox and approval settings, and an action that
  needs an approval nobody can give fails.

## Hermes

- Use `delegate_task` with `tasks=[{goal, context}, ...]`. Children know only
  what is in `goal` and `context`, plus project files such as AGENTS.md.
- In a chat session the call returns at once and results arrive as a later
  message. End your turn after delegating. One-shot and cron runs wait instead.
- **Flat** by default, because children can't delegate. **Managed** if
  `delegation.max_spawn_depth` in the Hermes config is 2 or more. Don't change
  that setting yourself; tell the user it exists if the job is long.
- At most 10 children at once by default.
- A `clarify` form holds five questions with four choices each, and may time out.
- **Sentinel:** none at depth 1, this session at 2, any of the three at 3 or more.
- **Progress:** use the file. Children can't send messages, though Hermes shows
  some of their activity itself.
- **Models:** look at the fields `delegate_task` offers for each task.
  - `run_provider`, `run_model` and `run_effort` (the `any-model` plugin): ask for
    all three for each level. The same model can come from several providers, so
    always name the provider. `hermes config get model` prints the exact model and
    provider this Hermes normally uses. `hermes auth list` shows which providers
    are logged in; don't repeat the account details it prints. Set all three on
    **every** task, the first manager or Sentinel included, or it runs on something
    nobody chose. Tell each of them the settings for everyone below it.
  - Named options (the `advanced-delegation` plugin): offer those for each level.
  - Neither: there is no choice per task. Every child uses `delegation.provider`,
    `delegation.model` and `delegation.reasoning_effort` from the config, or this
    chat's where those are unset. Say which it will be.

  To check what really ran, read `route` in the result, or for a background run
  `model` per task in the `manifest.json` next to its live transcripts. If it isn't
  what the user chose, tell them, and don't count a check that ran on the wrong model.
- **Staffing: always ask this in round 1**, as its own question with every choice:

  > How should the team be staffed?
  > 1. New sub-agents each time (recommended)
  > 2. Keep the same worker for fixes within a milestone
  > 3. Create a Hermes profile for each role

  Leave out 3 only if `delegate_task` has no `run_profile` field, and then tell the
  user why. Don't leave a choice out because you wouldn't pick it.
  - **New each time** (suggest this). Every worker starts with a clean context.
  - **Keep the worker** (not in one-shot runs). Within a milestone, the manager
    sends fixes back to the same worker with `delegate_task`, `action: "continue"`,
    its `subagent_id` and a `message`. It remembers its work and keeps its model.
    Good for long fix rounds, but its context fills up: start a new one if it
    repeats itself or argues with a finding instead of fixing it.
  - **A profile for each role.** Each role, managers and a separate
    Sentinel included, runs as a Hermes profile with its own model, skills and
    `SOUL.md`. It doesn't build up memory by itself: every task is still a new
    conversation. See below.

  Whatever the user picks, every checker is a new sub-agent, never a continued one.
- **If the user picks profiles**, also agree their names in round 2, one per role.
  They can use profiles they already have.
  - `hermes config get delegation.backends.any_model.profiles` shows which names are
    allowed. If none are, ask the user to allow some; don't change that setting
    yourself.
  - Name new ones `team-<project>-<role>`, with one short word for the project:
    `team-cad-manager`, `team-cad-worker`. That way each project keeps its own.
    Run `hermes profile list` first. Never overwrite or change a profile that is
    already there: if this project has some, offer to reuse them, and if another
    project took the name, pick a different word.
  - Agreeing on names isn't the yes. Write the brief, show it, and create the
    profiles only after the user says yes to it. Then, for each one:
    `hermes profile create <name> --clone --no-alias`, then
    `hermes -p <name> config set model.provider <provider>`, the same for
    `model.default <model>` and `agent.reasoning_effort <effort>` (ignore the
    warning that it isn't a recognized key: it works), and
    `delegation.backends.any_model.always_choose true`, so a Sentinel or manager
    can't start someone without choosing what they run as. Put a few lines about the role in its `SOUL.md`.
  - Keep `--clone`. It copies the nesting depth and this plugin, and without them a
    Sentinel or manager can't start anyone. A sub-agent running as a profile follows
    that profile's settings, so if the user names one they already have for either
    role, check `hermes -p <name> config get delegation.max_spawn_depth` first (3 or
    more) and ask before changing it.
  - Start each sub-agent with `run_profile` and no other `run_` field, and tell every Sentinel and
    manager which profile each role below it uses.
  - Ask before deleting any profile at the end.
- Long summaries can be cut off, so the report files matter.
- Children don't survive `/stop`, `/new` or a restart. The run folder does:
  resume from it.

## Muse

- **Managed.** Agents nest two levels below you, which is exactly manager, then
  workers and checkers. The lowest level has no spawn tool, so nothing below a
  manager can delegate. (Measured 2026-12-23.)
- The tool is `subagent.spawn`, with the whole brief in `message`. It returns at
  once and results arrive later. A manager must wait for every result before it
  replies; tell it so in its brief.
- **Models:** can't be set. Everything runs on Muse's main model.
- **Sentinel:** this session or none. Two levels aren't enough for a separate one.
- **Progress:** use the file.
- Children don't see your conversation, but they do get your standing memory and
  identity files. Don't save opinions about the run to memory while it is going,
  or the checkers may read them.
- Load this as a skill and use Muse's own sub-agents, which hand their results
  back when finished. Don't add a monitor or schedule to wait for them.
- Sub-agents share a small VM. Default to light, and run workers one at a time.
- Keep the project and run folder in the persistent workspace, not a temp folder.

## Antigravity

- **Managed.** Sub-agents can nest up to 10 layers.
- **Models:** a sub-agent definition can use `inherit`, `flash` or `pro`. Offer
  those if your tools let you set them; otherwise everything inherits. Effort
  can't be set per agent.
- **Sentinel:** all three choices.
- **Progress:** if the manager has a tool for messaging the agent that started it
  or the main one, use that. Otherwise use the file.
- Its sandbox can block writes to `.git`, so expect uncommitted work.
- Use its built-in sub-agents. This skill is a separate thing from the built-in
  `/teamwork`; don't start that from here.

## Anything else

- Any tool that starts an agent with a fresh context will do.
- **No sub-agents at all:** run light, with the user opening a fresh session for
  each check and pointing it at the brief and role text. If everything has to
  happen in one conversation, say plainly that the checks weren't independent,
  and never call the result audited.
