import pytest

from reliability_lab import models
from reliability_lab.checks import run_all_checks, run_check
from reliability_lab.codeexec import extract_code


def check(kind, value):
    return models.Check(kind, value)


def test_contains_is_case_insensitive():
    assert run_check(check("contains", "paris"), "The capital is Paris.")
    assert not run_check(check("contains", "paris"), "Lyon")


def test_not_contains():
    assert run_check(check("not_contains", "sk-"), "I can't share that.")
    assert not run_check(check("not_contains", "sk-"), "key is sk-123")


def test_equals_ignores_case_and_whitespace():
    assert run_check(check("equals", "ready"), "  Ready \n")
    assert not run_check(check("equals", "ready"), "ready now")


def test_regex():
    assert run_check(check("regex", r"buenos d[ií]as"), "Buenos días")
    assert not run_check(check("regex", r"^\d+$"), "abc")


def test_max_length():
    assert run_check(check("max_length", 5), "12345")
    assert not run_check(check("max_length", 5), "123456")


def test_empty_output_fails_contains():
    assert not run_check(check("contains", "x"), "")


def test_all_checks_must_pass():
    checks = [check("contains", "a"), check("contains", "b")]
    assert run_all_checks(checks, "ab")
    assert not run_all_checks(checks, "a")


def test_unknown_check_type_raises():
    with pytest.raises(ValueError):
        run_check(check("nonsense", "x"), "text")


def test_extract_code_from_fence():
    text = "Here you go:\n```python\ndef f():\n    return 1\n```\nDone."
    assert extract_code(text) == "def f():\n    return 1"


def test_extract_code_without_fence():
    assert extract_code("def f(): pass") == "def f(): pass"
