"""Check test-run configuration without starting a browser."""

from argparse import Namespace
from types import SimpleNamespace

import pytest
from conftest import pytest_configure

from config import DEFAULT_BASE_URL


@pytest.mark.parametrize(
    ("cli_url", "env_url", "expected"),
    [
        ("https://cli.example", "https://env.example", "https://cli.example"),
        (None, "https://env.example", "https://env.example"),
        (None, None, DEFAULT_BASE_URL),
    ],
)
def test_base_url_precedence(monkeypatch, tmp_path, cli_url, env_url, expected):
    if env_url is None:
        monkeypatch.delenv("BASE_URL", raising=False)
    else:
        monkeypatch.setenv("BASE_URL", env_url)
    options = Namespace(
        base_url=cli_url,
        tracing="off",
        screenshot="off",
        full_page_screenshot=False,
    )
    config = SimpleNamespace(
        rootpath=tmp_path,
        option=options,
        getoption=lambda name: getattr(options, name),
        getini=lambda name: DEFAULT_BASE_URL,
    )

    pytest_configure(config)

    assert options.base_url == expected
