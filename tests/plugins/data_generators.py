import pytest
from mimesis import Field
from mimesis.locales import Locale


@pytest.fixture()
def fake() -> Field:
    return Field(locale=Locale.EN)
