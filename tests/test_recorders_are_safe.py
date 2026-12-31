"""This package has no recorder of its own.

``pisama`` tests that none of its recorders can break or hold up the program they record
(``tests/test_recorders_are_safe.py`` there). That covers this package as long as it only
hands them on.
"""

import importlib
import inspect
import pkgutil

import pisama_agent_sdk


def test_everything_here_comes_from_pisama():
    own = set()
    for module in pkgutil.walk_packages(pisama_agent_sdk.__path__, "pisama_agent_sdk."):
        if module.name.endswith("__main__"):
            continue
        for name, thing in vars(importlib.import_module(module.name)).items():
            if inspect.isroutine(thing) or inspect.isclass(thing):
                if thing.__module__.startswith("pisama_agent_sdk"):
                    own.add(f"{module.name}.{name}")
    assert not own, "Write recorders in pisama, where they are tested, and hand them on here"
