"""
Fractal Core

The bottom layer of the Fractal stack: settings, exceptions, a service base
class, and the handful of utilities the layers above all reach for.

Everything here is deliberately dependency-free — nothing in this package
imports another Fractal library. That is what lets commands, events, processes
and the application context all build on it without importing each other.
"""

from fractal_core.exceptions import (
    AggregateRootError,
    DomainException,
    FractalException,
    ObjectNotFoundException,
)
from fractal_core.json_encoder import EnhancedEncoder
from fractal_core.loggers import init_logging
from fractal_core.service import Service
from fractal_core.settings import Settings
from fractal_core.string import (
    camel_case_to_spaces,
    camel_to_snake,
    slug_is_valid,
    slugify,
    snake_to_camel,
)
from fractal_core.subclasses import all_subclasses

__version__ = "1.1.0"

__all__ = [
    "AggregateRootError",
    "DomainException",
    "EnhancedEncoder",
    "FractalException",
    "ObjectNotFoundException",
    "Service",
    "Settings",
    "all_subclasses",
    "camel_case_to_spaces",
    "camel_to_snake",
    "init_logging",
    "slug_is_valid",
    "slugify",
    "snake_to_camel",
]
