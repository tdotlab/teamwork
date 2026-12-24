# Teamwork

A skill for big jobs. Your agent agrees on a brief with you, splits the work into milestones, hands them to sub-agents, and has separate sub-agents try to break each milestone before it counts as done.

The rule that carries it: whoever checks the work never sees the builder's reasoning.

It follows the public description of Google Antigravity's [`/teamwork`](https://antigravity.google/docs/teamwork/), written from scratch to run inside other agents. Each run stays within one agent. It doesn't make different agents work together.

This repo holds two things:

- **The skill**, in [`skills/teamwork`](skills/teamwork). It's plain Markdown and works on its own.
- **A Hermes plugin**, in [`hermes-plugin/any-model`](hermes-plugin/any-model). It's optional, and lets each sub-agent run on its own provider, model and effort. Hermes normally runs them all on one.

## Install

Claude Code, Codex, Antigravity and [others](https://github.com/vercel-labs/skills):

```sh
npx skills add tdotlab/teamwork -g
```

Hermes: clone the repo and add the full path of its `skills` folder to `skills.external_dirs` in `~/.hermes/config.yaml`. For the plugin:

```sh
hermes plugins install tdotlab/teamwork/hermes-plugin/any-model --enable
hermes config set delegation.backend any_model
```

Then start a new session. [What it adds, its limits and how to turn it off](hermes-plugin/README.md). To let managers start their own sub-agents, set `delegation.max_spawn_depth` to 3.

Muse: give it a link to the `skills/teamwork` folder and ask it to add it as a custom skill.

## Use

    /teamwork Move this app from Express to Fastify, with tests
    teamwork resume <name>

It asks its questions first, including the model and effort for each level where the agent supports that, and waits for your yes. Runs keep their state in `.teamwork/<name>/` inside the project, so a new session can pick one up.

It uses many more tokens than a normal session. Ask for "light" to keep that down.

## What has been tested

Small jobs, not a big real project yet. See [docs/STATUS.md](docs/STATUS.md).
