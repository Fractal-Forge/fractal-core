from abc import ABC


class Service(ABC):  # noqa: B024 - not decorative; see below
    """Base for an adapter the application context installs and health-checks.

    Both methods have a working default on purpose: a service that needs
    neither should still be a Service. So this class declares no abstract
    method of its own, and linters read ``ABC`` here as decoration.

    It is not. ``ABC`` puts ABCMeta in the MRO, and that is what makes
    ``@abstractmethod`` work in *subclasses*. Drop it, and a service that
    declares an abstract method of its own gets no enforcement at all — the
    class stays instantiable and the unimplemented method is discovered
    whenever something first calls it. Keeping ABC costs nothing and closes
    that hole for every service built on this one.

    ``install`` is a generator so an implementation can hold a resource open
    for the lifetime of the application — yield the service, and anything after
    the yield runs on teardown.

    ``context`` is the application context doing the installing. It is
    deliberately left unannotated: the context lives a layer above this one, and
    a real import here would point the bottom of the stack at the top for the
    sake of a type hint this default implementation does not even use.
    """

    @classmethod
    def install(cls, context):
        yield cls()

    def is_healthy(self) -> bool:
        return True
