"""Errors raised by the AI layer. Each carries a stable code the UI can translate."""


class AIError(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = 502,
        request_id: str | None = None,
        retry_after: int | None = None,
    ):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.request_id = request_id
        self.retry_after = retry_after
