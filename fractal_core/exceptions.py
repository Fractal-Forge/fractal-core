class FractalException(Exception):
    """Something is wrong with the application's own wiring.

    Distinct from :class:`DomainException`: this one means the framework was
    assembled wrong (a setting that was never defined, a context missing a
    service), not that a business rule was violated.
    """


class DomainException(Exception):
    """A business rule was violated.

    Carries the shape an HTTP layer needs to turn it into a response —
    ``code``, ``status_code``, ``payload``, ``headers`` — without the domain
    itself having to know about HTTP. Subclasses set ``code`` and
    ``status_code`` as class attributes; instances may override either.
    """

    def __init__(
        self, message, code=None, status_code=None, payload=None, headers=None
    ):
        super().__init__(message)
        self.message = message
        if status_code:
            self.status_code = status_code
        if code:
            self.code = code
        self.payload = payload
        self.headers = headers


class AggregateRootError(DomainException):
    code = "AGGREGATE_ROOT_ERROR"
    status_code = 405

    def __init__(self, message=None):
        if not message:
            message = "Actions can only be taken on aggregate root objects."
        super().__init__(message)


class ObjectNotFoundException(DomainException):
    code = "OBJECT_NOT_FOUND"
    status_code = 404

    def __init__(self, message=None):
        if not message:
            message = "Object not found!"
        super().__init__(message)
