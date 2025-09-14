import pytest

pytest_plugins = [
    "tests.plugins.data_generators",
    "tests.plugins.dependencies",
    "tests.plugins.repositories",
    "tests.plugins.users",
]
