from abc import ABC


class Service(ABC):  # noqa: B024 - see below
    """Base for an adapter the application context installs and health-checks.

    Inheriting ABC without declaring an abstract method enforces nothing — the
    class stays instantiable. It is kept anyway because dropping it would swap
    the metaclass of every Service subclass already running in production, and
    that is not a change worth making while lifting this code out of
    fractal-toolkit unchanged. Both methods have a working default on purpose:
    a service that needs neither should still be a Service.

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
