from contextlib import contextmanager

import pytest
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def dynamic_client():
    @contextmanager
    def _factory(dependency, repository, service):
        def get_test_service():
            return service(repository)

        app.dependency_overrides[dependency] = get_test_service

        client = TestClient(app)
        try:
            yield client
        finally:
            app.dependency_overrides.clear()

    return _factory
