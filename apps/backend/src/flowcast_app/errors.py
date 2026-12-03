"""Public errors contain controlled messages, never native exception details."""


class AppError(Exception):
    def __init__(self, status, code, message, **details):
        super().__init__(message)
        self.status, self.code, self.message, self.details = status, code, message, details


def unavailable(identifier, reason="artifact_invalid"):
    return AppError(
        503,
        "capability_unavailable",
        "Required capability is unavailable.",
        capability_id=identifier,
        reason=reason,
    )
