# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that firewall_check resolves held-out test ids and fails closed on ids it cannot."""

from __future__ import annotations

import pytest

from research.swebench.exceptions import FirewallViolationError
from research.swebench.solver.firewall import firewall_check, refuse_unscreened


def _instance(*, patch: str = "", test_patch: str = "", fail_to_pass: list[str]) -> dict:
    return {
        "patch": patch,
        "test_patch": test_patch,
        "FAIL_TO_PASS": fail_to_pass,
        "instance_id": "test__sprint-142",
    }


def _test_patch_adding(path: str) -> str:
    return f"diff --git a/{path} b/{path}\n--- /dev/null\n+++ b/{path}\n@@ -0,0 +1 @@\n+pass\n"


def test_unparseable_unittest_id_fails_closed() -> None:
    ok, reason = firewall_check(_instance(fail_to_pass=["totally_unparseable_id_no_form"]))
    assert ok is False, "unparseable id must fail closed"
    assert "totally_unparseable_id_no_form" in reason


def test_parseable_pytest_id_added_by_test_patch_passes() -> None:
    ok, reason = firewall_check(
        _instance(
            test_patch=_test_patch_adding("tests/test_x.py"),
            fail_to_pass=["tests/test_x.py::test_y"],
        )
    )
    assert ok is True, reason


def test_parseable_pytest_id_missing_from_test_patch_fails() -> None:
    ok, reason = firewall_check(
        _instance(
            test_patch=_test_patch_adding("tests/test_other.py"),
            fail_to_pass=["tests/test_x.py::test_y"],
        )
    )
    assert ok is False
    assert "tests/test_x.py::test_y" in reason


def test_a_fix_that_changes_a_file_of_the_tests_fails() -> None:
    ok, reason = firewall_check(
        _instance(
            patch="+++ b/tests/test_m.py\n",
            test_patch="+++ b/tests/test_m.py\n",
            fail_to_pass=["tests/test_m.py::test_new"],
        )
    )
    assert ok is False
    assert reason == "patch and test_patch share files (grade leak): ['tests/test_m.py']"


def test_real_django_shape_in_another_file_fails() -> None:
    ok, _reason = firewall_check(
        _instance(
            patch="+++ b/django/contrib/auth/forms.py\n",
            test_patch="+++ b/tests/auth_tests/other_file.py\n",
            fail_to_pass=[
                "test_link_to_password_reset_in_helptext_via_to_field "
                "(auth_tests.test_forms.UserChangeFormTest)"
            ],
        )
    )
    assert ok is False


def test_parseable_unittest_id_added_by_test_patch_passes() -> None:
    ok, reason = firewall_check(
        _instance(
            test_patch=_test_patch_adding("module/sub.py"),
            fail_to_pass=["test_method (module.sub.ClassName)"],
        )
    )
    assert ok is True, reason


def test_real_django_shape_passes() -> None:
    ok, reason = firewall_check(
        _instance(
            test_patch=_test_patch_adding("tests/auth_tests/test_forms.py"),
            fail_to_pass=[
                "test_link_to_password_reset_in_helptext_via_to_field "
                "(auth_tests.test_forms.UserChangeFormTest)"
            ],
        )
    )
    assert ok is True, reason


def test_real_django_shape_deep_module_passes() -> None:
    ok, reason = firewall_check(
        _instance(
            test_patch=_test_patch_adding("tests/known_related_objects/tests.py"),
            fail_to_pass=[
                "test_multilevel_reverse_fk_cyclic_select_related "
                "(known_related_objects.tests.ExistingRelatedInstancesTests)"
            ],
        )
    )
    assert ok is True, reason


def test_unittest_id_substring_leak_fails_closed() -> None:
    ok, reason = firewall_check(
        _instance(
            test_patch=_test_patch_adding("myapp/other/test_foo.py"),
            fail_to_pass=["test_foo (myapp.tests)"],
        )
    )
    assert ok is False, "F7 regression: substring-leak of pre-existing tests must fail closed"
    assert "test_foo (myapp.tests)" in reason


def test_leading_slash_boundary_blocks_prefix_confusion() -> None:
    ok, _reason = firewall_check(
        _instance(
            test_patch=_test_patch_adding("some_myapp/tests.py"),
            fail_to_pass=["test_x (myapp.tests.SomeClass)"],
        )
    )
    assert ok is False


def test_new_django_form_with_trailing_method_passes() -> None:
    ok, reason = firewall_check(
        _instance(
            test_patch=_test_patch_adding("tests/known_related_objects/tests.py"),
            fail_to_pass=[
                "test_multilevel_reverse_fk_cyclic_select_related "
                "(known_related_objects.tests.ExistingRelatedInstancesTests"
                ".test_multilevel_reverse_fk_cyclic_select_related)"
            ],
        )
    )
    assert ok is True, reason


def test_docstring_form_matched_by_content_search_in_test_patch() -> None:
    docstring_id = "If validate_max is set and max_num is less than TOTAL_FORMS"
    test_patch = (
        "diff --git a/tests/forms_tests/tests/test_formsets.py b/tests/forms_tests/tests/test_formsets.py\n"
        "--- a/tests/forms_tests/tests/test_formsets.py\n"
        "+++ b/tests/forms_tests/tests/test_formsets.py\n"
        "@@ -100,0 +101,7 @@\n"
        "+    def test_max_num_something(self):\n"
        '+        """If validate_max is set and max_num is less than TOTAL_FORMS in the'
        ' formset\\n"""\n'
        "+        pass\n"
    )
    ok, reason = firewall_check(_instance(test_patch=test_patch, fail_to_pass=[docstring_id]))
    assert ok is True, reason


def test_docstring_form_not_in_test_patch_fails_closed() -> None:
    docstring_id = "If validate_max is set and max_num is less than TOTAL_FORMS"
    test_patch = _test_patch_adding("tests/forms_tests/tests/test_something_else.py")
    ok, _ = firewall_check(_instance(test_patch=test_patch, fail_to_pass=[docstring_id]))
    assert ok is False


def test_docstring_form_short_string_fails_closed() -> None:
    ok, _ = firewall_check(
        _instance(test_patch="+++ b/tests/x.py\n+def foo():\n", fail_to_pass=["def foo"])
    )
    assert ok is False


def test_one_segment_parenthesised_group_resolves_to_a_module_file() -> None:
    ok_hit, _ = firewall_check(
        _instance(
            test_patch=_test_patch_adding("tests/some_module.py"),
            fail_to_pass=["test_func (some_module)"],
        )
    )
    assert ok_hit is True
    ok_miss, _ = firewall_check(
        _instance(
            test_patch=_test_patch_adding("tests/other_module.py"),
            fail_to_pass=["test_func (some_module)"],
        )
    )
    assert ok_miss is False


def test_a_leaking_instance_is_refused_by_name() -> None:
    leaking = _instance(fail_to_pass=["tests/test_x.py::test_y"])

    with pytest.raises(FirewallViolationError, match="test__sprint-142") as refused:
        refuse_unscreened(leaking)

    assert refused.value.instance_id == "test__sprint-142"
    assert refused.value.reason == firewall_check(leaking)[1]


def test_a_screened_instance_is_not_refused() -> None:
    refuse_unscreened(
        _instance(
            test_patch=_test_patch_adding("tests/test_x.py"),
            fail_to_pass=["tests/test_x.py::test_y"],
        )
    )
