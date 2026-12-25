"""Run with Hermes's Python and its source folder on PYTHONPATH (see ../README.md)."""
import importlib.util
import pathlib
import unittest

from agent.delegation_provider import RESERVED_TASK_PARAMETERS, ROUTE_KEYS, DelegationRouteError

PLUGIN = pathlib.Path(__file__).resolve().parents[1] / "any-model" / "__init__.py"
spec = importlib.util.spec_from_file_location("any_model", PLUGIN)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

BASE = {"model": "base-model", "provider": "base", "base_url": "http://base", "api_key": "k", "service_tier": "fast",
        "reasoning_effort": "low", "fallback_providers": [{"provider": "x", "model": "y"}]}


def route(task=None, settings=None, base=None):
    config = dict(BASE if base is None else base)
    if settings is not None:
        config["backends"] = {"any_model": settings}
    return module.AnyModel().route_task({"goal": "g", "context": None, "index": 0, **(task or {})}, config)


class RouteTests(unittest.TestCase):
    def refused(self, text, *args, **kwargs):
        with self.assertRaises(DelegationRouteError) as caught:
            route(*args, **kwargs)
        self.assertIn(text, str(caught.exception))

    def test_nothing_asked_is_the_default_route(self):
        self.assertEqual(route(), {k: v for k, v in BASE.items() if k != "service_tier"})

    def test_always_choose_needs_a_full_choice(self):
        on = {"always_choose": True, "profiles": ["team-*"]}
        self.refused("run_provider, run_model, run_effort", None, on)
        self.refused("run_provider, run_effort", {"run_model": "m2"}, on)
        self.refused("Missing: run_provider, run_model.", {"run_effort": "low"}, on)
        self.refused("Missing: run_effort.", {"run_provider": "p", "run_model": "m2"}, on)
        self.assertEqual(route({"run_profile": "team-a"}, on)["profile"], "team-a")
        self.assertEqual(route({"run_provider": "p", "run_model": "m2", "run_effort": "low"}, on)["model"], "m2")
        self.assertEqual(route(None, {"always_choose": False})["model"], "base-model")
        self.assertIn("must set", module.AnyModel().description({"backends": {"any_model": on}}))
        self.assertNotIn("must set", module.AnyModel().description({}))

    def test_full_choice_carries_nothing_from_the_usual_route(self):
        got = route({"run_provider": "OpenRouter", "run_model": "a/B:free", "run_effort": "HIGH"})
        got.pop("label")
        self.assertEqual(got, {"provider": "openrouter", "model": "a/B:free", "reasoning_effort": "high",
                               "fallback_providers": []})

    def test_model_alone_keeps_the_usual_provider_without_fallback(self):
        got = route({"run_model": "m2"})
        self.assertEqual((got["provider"], got["base_url"], got["model"], got["fallback_providers"]),
                         ("base", "http://base", "m2", []))

    def test_effort_alone_changes_only_effort(self):
        got = route({"run_effort": "xhigh"})
        self.assertEqual((got["model"], got["reasoning_effort"], got["fallback_providers"]),
                         ("base-model", "xhigh", BASE["fallback_providers"]))

    def test_bad_requests_are_refused(self):
        self.refused("needs run_model", {"run_provider": "openrouter"})
        self.refused("can't be auto", {"run_provider": "auto", "run_model": "m"})
        self.refused("non-empty", {"run_model": "  "})
        self.refused("non-empty", {"run_model": 5})

    def test_provider_list(self):
        self.refused("allows these providers", {"run_provider": "nous", "run_model": "m"}, {"providers": ["base"]})
        self.refused("none", {"run_provider": "nous", "run_model": "m"}, {"providers": []})
        self.refused("must be a list", {"run_provider": "nous", "run_model": "m"}, {"providers": {"a": 1}})
        self.assertEqual(route({"run_provider": "nous", "run_model": "m"}, {"providers": ["Nous"]})["provider"], "nous")

    def test_profiles_need_permission(self):
        self.refused("hasn't allowed", {"run_profile": "tal"})
        self.refused("hasn't allowed", {"run_profile": "tal"}, {"profiles": ["team-*"]})
        self.refused("can't be combined", {"run_profile": "team-a", "run_model": "m"}, {"profiles": ["team-*"]})
        self.assertEqual(route({"run_profile": "team-a"}, {"profiles": ["team-*"]})["profile"], "team-a")

    def test_fields_fit_hermes(self):
        self.assertFalse(set(module.AnyModel().task_parameters({})) & set(RESERVED_TASK_PARAMETERS))
        self.assertLessEqual(set(route({"run_provider": "p", "run_model": "m", "run_effort": "low"})), set(ROUTE_KEYS))


if __name__ == "__main__":
    unittest.main()
