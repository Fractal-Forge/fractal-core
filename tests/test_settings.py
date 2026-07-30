import os

import pytest

from fractal_core import DomainException, FractalException, Settings


class AppSettings(Settings):
    def load(self):
        self.DEBUG = os.getenv("DEBUG", "false") == "true"
        self.NAME = os.getenv("NAME", "unnamed")


@pytest.fixture(autouse=True)
def reset_singleton():
    """Isolate every test from the cached instance.

    ``__new__`` stores the instance on ``cls``, so it lands on ``AppSettings``
    rather than on ``Settings`` — clearing the base class would not undo it.
    """
    AppSettings.instance = None
    Settings.instance = None
    yield
    AppSettings.instance = None
    Settings.instance = None


def test_load_runs_on_first_instantiation(monkeypatch):
    monkeypatch.setenv("NAME", "fractal")

    assert AppSettings(dotenv=False).NAME == "fractal"


def test_load_falls_back_to_its_defaults(monkeypatch):
    monkeypatch.delenv("NAME", raising=False)

    assert AppSettings(dotenv=False).NAME == "unnamed"


def test_the_same_instance_comes_back(monkeypatch):
    monkeypatch.setenv("NAME", "fractal")
    first = AppSettings(dotenv=False)

    assert AppSettings(dotenv=False) is first


def test_a_later_environment_change_does_not_leak_in(monkeypatch):
    """The singleton reads the environment once, on purpose."""
    monkeypatch.setenv("NAME", "fractal")
    settings = AppSettings(dotenv=False)

    monkeypatch.setenv("NAME", "changed")

    assert settings.NAME == "fractal"


def test_a_dotenv_next_to_root_dir_is_loaded(tmp_path, monkeypatch):
    monkeypatch.delenv("NAME", raising=False)
    (tmp_path / ".env").write_text("NAME=from-dotenv\n")

    class RootedSettings(AppSettings):
        ROOT_DIR = str(tmp_path)

    try:
        assert RootedSettings().NAME == "from-dotenv"
    finally:
        RootedSettings.instance = None


def test_the_environment_wins_over_the_dotenv_file(tmp_path, monkeypatch):
    """load_dotenv does not override what is already set, and should not.

    A deployment passes real configuration in as environment variables; a .env
    checked out alongside the code is a development default.
    """
    (tmp_path / ".env").write_text("NAME=from-dotenv\n")
    monkeypatch.setenv("NAME", "from-environment")

    class RootedSettings(AppSettings):
        ROOT_DIR = str(tmp_path)

    try:
        assert RootedSettings().NAME == "from-environment"
    finally:
        RootedSettings.instance = None


def test_reload_applies_defaults_and_reruns_load():
    settings = AppSettings(dotenv=False)

    settings.reload({"NAME": "reloaded", "DEBUG": "true"})

    assert settings.NAME == "reloaded"
    assert settings.DEBUG is True


def test_get_parameters_returns_them_in_order(monkeypatch):
    monkeypatch.setenv("NAME", "fractal")
    monkeypatch.setenv("DEBUG", "true")
    settings = AppSettings(dotenv=False)

    assert settings.get_parameters(["NAME", "DEBUG"]) == ("fractal", True)


def test_get_parameters_names_the_missing_setting():
    settings = AppSettings(dotenv=False)

    with pytest.raises(FractalException, match="MISSING"):
        settings.get_parameters(["NAME", "MISSING"])


def test_a_missing_setting_is_a_wiring_error_not_a_domain_one():
    """Wiring errors and business-rule violations are different failures.

    An HTTP layer maps DomainException onto a response; a setting that was
    never defined is not something to hand a caller.
    """
    settings = AppSettings(dotenv=False)

    with pytest.raises(FractalException) as excinfo:
        settings.get_parameters(["MISSING"])

    assert not isinstance(excinfo.value, DomainException)
