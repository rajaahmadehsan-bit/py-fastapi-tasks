class ServiceError(Exception):
    """Base class for business-logic errors (mapped to HTTP 400)."""


class NotFoundError(ServiceError):
    """Requested entity does not exist (mapped to HTTP 404)."""

    def __init__(self, entity: str, entity_id: int) -> None:
        super().__init__(f"{entity} {entity_id} not found")
        self.entity = entity
        self.entity_id = entity_id


class ConflictError(ServiceError):
    """Entity would violate a uniqueness rule (mapped to HTTP 409)."""
