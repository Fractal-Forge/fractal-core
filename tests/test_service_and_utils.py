import logging

import pytest

from fractal_core import Service, all_subclasses, init_logging


class Base:
    pass


class Child(Base):
    pass


class GrandChild(Child):
    pass


class Sibling(Base):
    pass


def test_all_subclasses_is_transitive():
    assert all_subclasses(Base) == {Child, GrandChild, Sibling}


def test_all_subclasses_of_a_leaf_is_empty():
    assert all_subclasses(GrandChild) == set()


class Mailer(Service):
    pass


class BrokenMailer(Service):
    def is_healthy(self) -> bool:
        return False


def test_install_yields_an_instance():
    installed = list(Mailer.install(context=None))

    assert len(installed) == 1
    assert isinstance(installed[0], Mailer)


def test_install_takes_a_context_it_does_not_need():
    """The context is passed for implementations that do need it.

    The parameter is intentionally unannotated — the application context sits a
    layer above this package, and importing it here would point the bottom of
    the stack at the top for a hint the default implementation never uses.
    """
    assert list(Mailer.install(context=object()))


def test_a_service_is_healthy_by_default():
    assert Mailer().is_healthy()


def test_a_service_can_report_itself_unhealthy():
    assert not BrokenMailer().is_healthy()


def test_init_logging_configures_the_app_logger():
    logger = logging.getLogger("app")
    before = list(logger.handlers)
    try:
        logger.handlers.clear()

        init_logging("DEBUG")

        assert logger.level == logging.DEBUG
        assert logger.handlers
    finally:
        logger.handlers[:] = before


# --------------------------------------------------------------------------- #
# Why Service inherits ABC even though it declares nothing abstract
# --------------------------------------------------------------------------- #
def test_a_service_subclass_can_enforce_its_own_abstract_methods():
    """This is what ABC on the base buys, and it is not decoration.

    ABC puts ABCMeta in the MRO, which is what makes @abstractmethod work in
    subclasses. Without it a service could declare an abstract method and get
    no enforcement: the class stays instantiable and the missing implementation
    surfaces whenever something first calls it.
    """
    from abc import abstractmethod

    class Transport(Service):
        @abstractmethod
        def send(self, message: str) -> None:
            """Subclasses must provide this."""

    with pytest.raises(TypeError, match="send"):
        Transport()


def test_that_enforcement_really_comes_from_the_base():
    """The same subclass, on a base without ABC, is silently constructible."""
    from abc import abstractmethod

    class PlainBase:
        pass

    class Transport(PlainBase):
        @abstractmethod
        def send(self, message: str) -> None:
            """Declared abstract, enforced by nothing."""

    assert Transport() is not None


def test_a_service_with_both_defaults_is_still_constructible():
    """Service itself stays usable — that is why it declares nothing abstract."""

    class Bare(Service):
        pass

    assert Bare().is_healthy()
