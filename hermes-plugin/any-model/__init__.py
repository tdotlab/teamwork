"""Per-task provider, model and reasoning effort for Hermes ``delegate_task``.

Adds four optional fields to each task: ``run_provider``, ``run_model``, ``run_effort`` and
``run_profile``. A task that sets none of them runs exactly as under the default backend, unless
``always_choose`` is on. Then each task needs ``run_profile``, or all three of the others.
Hermes reserves the names ``provider`` and ``model``, hence the prefix.

Settings, all optional, under ``delegation.backends.any_model`` in config.yaml:

    providers: [openai-codex, openrouter]   # only these may be named; unset = any you are logged in to
    profiles: ["team-*"]                    # profiles tasks may run as (wildcards work); unset = none
    always_choose: true                     # refuse a task without a full choice (below); unset = false
"""

from __future__ import annotations

from fnmatch import fnmatchcase
from typing import Any, Mapping

from agent.delegation_provider import DelegationProvider, DelegationRouteError

FIELDS = ("run_provider", "run_model", "run_effort", "run_profile")


def _names(settings: Mapping[str, Any], key: str) -> list[str] | None:
    """A list setting as lowercase names, or None when it isn't set."""
    raw = settings.get(key)
    if raw is None:
        return None
    if isinstance(raw, str):
        raw = [raw]
    if not isinstance(raw, list):
        raise DelegationRouteError(f"delegation.backends.any_model.{key} must be a list. Ask the user to fix it.")
    return [str(name).strip().lower() for name in raw if str(name).strip()]


class AnyModel(DelegationProvider):
    @property
    def name(self) -> str:
        return "any_model"

    @property
    def display_name(self) -> str:
        return "Any model"

    @property
    def summary(self) -> str:
        return "Each task can name its own provider, model and reasoning effort."

    def task_parameters(self, config: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
        return {
            "run_provider": {"type": "string", "description": "Provider id to run this sub-agent on, such as "
                             "openai-codex or openrouter. Needs run_model."},
            "run_model": {"type": "string", "description": "Model id, exactly as that provider spells it. Without "
                          "run_provider it runs on the usual provider."},
            "run_effort": {"type": "string", "description": "Reasoning effort: none, minimal, low, medium, high, "
                           "xhigh, max or ultra. Not every model has every level."},
            "run_profile": {"type": "string", "description": "Run as this Hermes profile, with its own model, skills "
                            "and logins. Can't be combined with the other run_ fields. The user must have allowed it."},
        }

    def description(self, config: Mapping[str, Any]) -> str:
        if self.settings(config).get("always_choose") is True:
            use = ("Every task must set run_profile, or run_model with run_provider and run_effort: a task without "
                   "them is refused. Use what you were told for that role. ")
        else:
            use = ("Tasks can set run_provider, run_model and run_effort. Use them when the user has chosen what a "
                   "sub-agent runs on; otherwise leave them out and it runs on the usual model. ")
        return (use + "A sub-agent's own "
                "sub-agents don't inherit your choice for them, so tell it what to set. To check what really ran, "
                "read `route` in the result, or for a background run `model` per task in the manifest.json next to "
                "its live transcripts.")

    def route_task(self, task: Mapping[str, Any], config: Mapping[str, Any]) -> dict[str, Any]:
        asked = {}
        for field in FIELDS:
            value = task.get(field)
            if value is None:
                continue
            if not isinstance(value, str) or not value.strip():
                raise DelegationRouteError(f"{field} must be a non-empty string. Leave it out for the usual one.")
            asked[field] = value.strip()

        # The delegation section's own route, as the default backend builds it.
        usual = {k: v for k, v in config.items() if k != "service_tier"}
        settings = self.settings(config)
        if settings.get("always_choose") is True and "run_profile" not in asked:
            missing = [f for f in FIELDS if f != "run_profile" and f not in asked]
            if missing:
                raise DelegationRouteError(
                    f"This task doesn't fully say what to run as. Missing: {', '.join(missing)}. Set run_profile, or "
                    "run_provider, run_model and run_effort, to what you were told for this role. If you weren't "
                    "told, ask whoever started you.")
        if not asked:
            return usual

        if "run_profile" in asked:
            return self._profile(asked, settings)

        provider, model = asked.get("run_provider", "").lower(), asked.get("run_model")
        if provider:
            allowed = _names(settings, "providers")
            if provider == "auto":
                raise DelegationRouteError("run_provider can't be auto. Name the provider.")
            if allowed is not None and provider not in allowed:
                raise DelegationRouteError(
                    f"The user allows these providers: {', '.join(allowed) or 'none'}. Not {provider}.")
            if not model:
                raise DelegationRouteError(f"run_provider {provider} needs run_model too.")
            route: dict[str, Any] = {"provider": provider}
        else:
            route = usual
        if model:
            # A named model either runs or fails. Falling back to another would hide that.
            route = {**route, "model": model, "fallback_providers": []}
        if "run_effort" in asked:
            route["reasoning_effort"] = asked["run_effort"].lower()
        route["label"] = " ".join(filter(None, (provider, model, asked.get("run_effort"))))
        return route

    @staticmethod
    def _profile(asked: dict[str, str], settings: Mapping[str, Any]) -> dict[str, Any]:
        if len(asked) > 1:
            raise DelegationRouteError("run_profile can't be combined with other run_ fields: the profile sets them.")
        profile = asked["run_profile"].lower()
        allowed = _names(settings, "profiles") or []
        if not any(fnmatchcase(profile, pattern) for pattern in allowed):
            raise DelegationRouteError(
                f"The user hasn't allowed sub-agents to run as profile {profile}. They can add it under "
                "delegation.backends.any_model.profiles. Don't change that yourself.")
        return {"profile": profile, "label": f"profile {profile}"}


def register(ctx) -> None:
    ctx.register_delegation_provider(AnyModel())
