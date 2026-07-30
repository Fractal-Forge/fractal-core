import os
from io import StringIO
from typing import List, Tuple

from dotenv import load_dotenv

from fractal_core.exceptions import FractalException


class Settings:
    """Process-wide configuration, loaded once from the environment.

    A singleton by construction: the first instantiation loads ``.env`` (from
    ``ROOT_DIR`` when the subclass defines one) and calls :meth:`load`; every
    later ``Settings()`` returns that same instance. Subclass it and read the
    values you need off ``os.environ`` in :meth:`load`.
    """

    instance = None

    def __new__(cls, dotenv=True, *args, **kwargs):
        if not isinstance(cls.instance, cls):
            cls.instance = object.__new__(cls, *args, **kwargs)
            if dotenv:
                dotenv_path = None
                if root_dir := getattr(cls, "ROOT_DIR", None):
                    dotenv_path = os.path.join(root_dir, ".env")
                load_dotenv(dotenv_path)
            cls.instance.load()
        return cls.instance

    def load(self):
        """Define here your settings."""

    def reload(self, defaults: dict):
        filelike = StringIO("\n".join([f"{k}={v}" for k, v in defaults.items()]))
        filelike.seek(0)
        load_dotenv(stream=filelike, override=True)
        self.load()
        Settings.instance = self

    def get_parameters(self, parameters: List[str]) -> Tuple:
        """Read several settings at once, failing on the first one missing."""
        for parameter in parameters:
            if not hasattr(self, parameter):
                raise FractalException(f"Settings does not provide '{parameter}'")
        return tuple(getattr(self, p) for p in parameters)
