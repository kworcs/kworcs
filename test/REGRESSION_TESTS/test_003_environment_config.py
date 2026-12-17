import pytest

from kworcs.application.ApplicationServices.Environment import Environment
from kworcs.infrastructure.bootstrap.AppFactory import AppFactory
from kworcs.infrastructure.config.AppConfig import AppConfig


@pytest.mark.parametrize(
    "environment, expected_resolver",
    [
        (Environment.TEST, "resolve_test_config"),
        (Environment.DEV, "resolve_dev_config"),
        (Environment.STAGE, "resolve_stage_config"),
        (Environment.USER, "resolve_installation_config"),
    ],
)
def test_environment_uses_correct_config(
    monkeypatch,
    environment,
    expected_resolver,
):
    expected_config = object()
    called_resolver = None

    def fake_resolver(*args):
        nonlocal called_resolver
        called_resolver = expected_resolver
        return expected_config

    monkeypatch.setattr(
        target=AppConfig,
        name=expected_resolver,
        value=fake_resolver,
    )

    result = AppFactory.get_app_config(
        env=environment,
        environment_paths=None,
    )

    assert result is expected_config
    assert called_resolver == expected_resolver

