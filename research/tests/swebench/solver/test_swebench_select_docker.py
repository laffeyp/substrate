# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Unit tests for the non-Docker parts of select_docker (the image name + the firewall-keeping
regression command). The real DockerTestRunner.run is verified by scripts/docker_runner_smoke.py
against a live image."""

from research.swebench.solver.docker_test_runner import (
    MODULE_LABEL_RUNNER,
    PATH_RUNNER,
    build_regression_command,
    cmd_takes_paths,
    instance_image,
    path_to_module_label,
    runner_flavor,
)

_FLASK_SPEC = {"install": "python -m pip install -e .", "test_cmd": "pytest -rA"}


def test_instance_image_name() -> None:
    assert (
        instance_image("pallets__flask-4045")
        == "swebench/sweb.eval.x86_64.pallets_1776_flask-4045:latest"
    )


def test_build_regression_command_reuses_repo_install_and_runner() -> None:
    cmd = build_regression_command(_FLASK_SPEC, ["tests/test_json.py"])
    assert "conda activate testbed" in cmd
    assert "python -m pip install -e ." in cmd
    assert "--continue-on-collection-errors" in cmd
    assert cmd.endswith("pytest -rA --continue-on-collection-errors tests/test_json.py")


def test_build_regression_command_empty_when_no_files() -> None:
    assert build_regression_command(_FLASK_SPEC, []) == ""


def test_cmd_takes_paths() -> None:
    assert cmd_takes_paths("pytest -rA") is True
    assert cmd_takes_paths("python -m pytest") is True
    assert cmd_takes_paths("./tests/runtests.py --settings=test_sqlite") is False


def test_runner_flavor_detects_pytest_and_module_label():
    assert runner_flavor("pytest -rA") == PATH_RUNNER
    assert runner_flavor("python -m pytest") == PATH_RUNNER
    assert runner_flavor("./tests/runtests.py --settings=test_sqlite") == MODULE_LABEL_RUNNER
    assert runner_flavor("python -m unittest") == MODULE_LABEL_RUNNER
    assert runner_flavor("some-custom-runner --flags") == PATH_RUNNER


def test_path_to_module_label_conversions():
    assert path_to_module_label("myapp/tests/foo.py") == "myapp.tests.foo"
    assert path_to_module_label("tests/regressiontests/test_x.py") == "tests.regressiontests.test_x"
    assert path_to_module_label("myapp/tests/__init__.py") == "myapp.tests"
    assert path_to_module_label("setup.cfg") == "setup.cfg"


def test_build_regression_command_django_uses_module_labels_post_F5():
    django_spec = {
        "install": "python -m pip install -e .",
        "test_cmd": "./tests/runtests.py --settings=test_sqlite",
    }
    cmd = build_regression_command(django_spec, ["myapp/tests.py", "other/tests/foo.py"])
    assert "conda activate testbed" in cmd
    assert "python -m pip install -e ." in cmd
    assert "./tests/runtests.py --settings=test_sqlite" in cmd
    assert "myapp.tests" in cmd
    assert "other.tests.foo" in cmd
    assert "myapp/tests.py" not in cmd
    assert "--continue-on-collection-errors" not in cmd


def test_build_regression_command_module_label_drops_non_python_entries():
    django_spec = {"install": "python -m pip install -e .", "test_cmd": "./tests/runtests.py"}
    cmd = build_regression_command(django_spec, ["myapp/tests.py", "setup.cfg"])
    assert "myapp.tests" in cmd
    assert "setup.cfg" not in cmd
    assert build_regression_command(django_spec, ["setup.cfg", "conftest.ini"]) == ""


def test_cmd_takes_paths_legacy_alias():
    assert cmd_takes_paths("pytest -rA") is True
    assert cmd_takes_paths("./tests/runtests.py") is False
