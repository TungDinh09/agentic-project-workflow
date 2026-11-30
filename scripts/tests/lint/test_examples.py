"""Run every `>>>` example in the docstrings of scripts.lint.

This way an example cannot drift from the code unnoticed.
"""
import doctest
import importlib
import pkgutil

import scripts.lint


def load_tests(loader, tests, pattern):
    """unittest hook: add the doctests of every module to the suite."""
    for module in pkgutil.walk_packages(scripts.lint.__path__, "scripts.lint."):
        tests.addTests(doctest.DocTestSuite(importlib.import_module(module.name)))
    return tests
