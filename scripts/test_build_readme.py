"""Offline tests for the resource data and the README generator."""

import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_readme import (  # noqa: E402
    DATA_PATH,
    README_PATH,
    build_readme,
    iter_resources,
    load_data,
    problems,
    render_resource,
)


def resource(**changes) -> dict:
    base = {
        "id": "foo",
        "name": "Foo",
        "url": "https://a.com/",
        "description": "A short description.",
        "level": "beginner",
        "access": "free",
        "requires": [],
    }
    return {**base, **changes}


def data_with(*resources: dict, paths: list | None = None) -> dict:
    return {
        "sections": [{"title": "S", "resources": list(resources)}],
        "paths": paths or [],
    }


def zero_cost_path(*ids: str) -> dict:
    return {
        "id": "zero-cost",
        "title": "Learn AI with $0",
        "text": "Checked on {checked}.",
        "checked": "2027-01-01",
        "name": "Start",
        "goal": "Get going.",
        "needs": ["A computer"],
        "steps": [{"title": "Start", "stop": "start", "text": "Do it.", "resources": list(ids)}],
    }


class RealDataTest(unittest.TestCase):
    def setUp(self):
        self.data = load_data(DATA_PATH)

    def test_data_is_valid(self):
        self.assertEqual(problems(self.data), [])

    def test_readme_matches_the_data(self):
        self.assertEqual(
            README_PATH.read_text(encoding="utf-8"),
            build_readme(self.data),
            "README.md is out of date. Run: python scripts/build_readme.py",
        )

    def test_every_resource_appears_once(self):
        readme = build_readme(self.data)
        for item in iter_resources(self.data):
            self.assertEqual(readme.count(render_resource(item)), 1, item["id"])


class ValidationTest(unittest.TestCase):
    def assertProblem(self, data: dict, text: str):
        found = problems(data)
        self.assertTrue(any(text in item for item in found), found)

    def test_valid_resource_has_no_problems(self):
        self.assertEqual(problems(data_with(resource())), [])

    def test_missing_and_unknown_fields(self):
        broken = resource(acess="free")
        del broken["access"]
        self.assertProblem(data_with(broken), "missing access")
        self.assertProblem(data_with(broken), "unknown field acess")

    def test_values_outside_the_vocabulary(self):
        for field, value in [("level", "easy"), ("access", "trial"), ("requires", ["cobol"])]:
            self.assertProblem(data_with(resource(**{field: value})), field)

    def test_url_and_description_format(self):
        self.assertProblem(data_with(resource(url="http://a.com/")), "https")
        self.assertProblem(data_with(resource(description="No full stop")), "full stop")

    def test_duplicates(self):
        self.assertProblem(data_with(resource(), resource(url="https://b.com/")), "duplicate id")
        self.assertProblem(data_with(resource(), resource(id="bar", url="https://a.com")), "duplicate url")

    def test_path_with_unknown_resource(self):
        self.assertProblem(data_with(resource(), paths=[zero_cost_path("nope")]), "nope")

    def test_zero_cost_path_refuses_paid_material(self):
        for access in ("free-tier", "partly-free", "preview"):
            data = data_with(resource(access=access), paths=[zero_cost_path("foo")])
            self.assertProblem(data, "zero-cost")
        self.assertEqual(problems(data_with(resource(), paths=[zero_cost_path("foo")])), [])

    def test_path_with_missing_or_repeated_parts(self):
        path = zero_cost_path("foo")
        del path["goal"]
        del path["steps"][0]["stop"]
        self.assertProblem(data_with(resource(), paths=[path]), "zero-cost: missing goal")
        self.assertProblem(data_with(resource(), paths=[path]), "step 1: missing stop")

        path = zero_cost_path("foo")
        path["steps"] *= 2
        self.assertProblem(data_with(resource(), paths=[path]), "duplicate stop start")
        twice = [zero_cost_path("foo"), zero_cost_path("foo")]
        self.assertProblem(data_with(resource(), paths=twice), "duplicate path id")


class RenderTest(unittest.TestCase):
    def test_resource_line(self):
        self.assertEqual(
            render_resource(resource(access="open-source", pick=True)),
            "* [Foo](https://a.com/): A short description. `Beginner` `Open source` `Editor's pick`",
        )

    def test_website_path_is_not_in_the_readme(self):
        data = load_data(DATA_PATH)
        before = build_readme(data)
        extra = {**copy.deepcopy(data["paths"][0]), "id": "extra", "website_only": True}
        data["paths"].append({**extra, "title": "Only on the website"})
        self.assertEqual(build_readme(data), before)

    def test_changing_the_data_changes_the_readme(self):
        data = load_data(DATA_PATH)
        changed = copy.deepcopy(data)
        next(iter_resources(changed))["description"] = "Something new."
        self.assertNotEqual(build_readme(data), build_readme(changed))


if __name__ == "__main__":
    unittest.main()
