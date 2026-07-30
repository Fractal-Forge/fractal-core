import pytest

from fractal_core import (
    AggregateRootError,
    DomainException,
    FractalException,
    ObjectNotFoundException,
)


def test_domain_exception_keeps_its_message():
    exc = DomainException("nope")

    assert exc.message == "nope"
    assert str(exc) == "nope"


def test_domain_exception_carries_the_http_shape():
    exc = DomainException(
        "nope",
        code="NOPE",
        status_code=418,
        payload={"field": "name"},
        headers={"X-Reason": "nope"},
    )

    assert (exc.code, exc.status_code) == ("NOPE", 418)
    assert exc.payload == {"field": "name"}
    assert exc.headers == {"X-Reason": "nope"}


def test_subclasses_bring_their_own_code_and_status():
    assert (ObjectNotFoundException().code, ObjectNotFoundException().status_code) == (
        "OBJECT_NOT_FOUND",
        404,
    )
    assert (AggregateRootError().code, AggregateRootError().status_code) == (
        "AGGREGATE_ROOT_ERROR",
        405,
    )


@pytest.mark.parametrize("exc_class", [ObjectNotFoundException, AggregateRootError])
def test_subclasses_have_a_default_message(exc_class):
    assert str(exc_class())


def test_a_subclass_message_can_be_overridden():
    assert str(ObjectNotFoundException("no such road")) == "no such road"


def test_a_wiring_error_is_not_a_domain_error():
    """They are separate hierarchies on purpose — see FractalException."""
    assert not issubclass(FractalException, DomainException)
    assert not issubclass(DomainException, FractalException)
