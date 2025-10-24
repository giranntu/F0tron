"""
Custom exceptions for F0tron.

Following Linus's principle: "Talk is cheap. Show me the code."
Clear, specific exceptions help debug issues quickly.
"""


class F0tronError(Exception):
    """Base exception for all F0tron errors."""

    def __init__(self, message: str, details: dict = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}

    def __str__(self):
        if self.details:
            return f"{self.message} | Details: {self.details}"
        return self.message


class DataProviderError(F0tronError):
    """Raised when a data provider fails."""

    pass


class APIError(F0tronError):
    """Raised when an external API call fails."""

    def __init__(self, message: str, status_code: int = None, response: str = None):
        super().__init__(message, {"status_code": status_code, "response": response})
        self.status_code = status_code
        self.response = response


class RateLimitError(APIError):
    """Raised when API rate limit is exceeded."""

    pass


class ValidationError(F0tronError):
    """Raised when data validation fails."""

    pass


class ConfigurationError(F0tronError):
    """Raised when configuration is invalid or missing."""

    pass


class CacheError(F0tronError):
    """Raised when cache operations fail."""

    pass


class AnalysisError(F0tronError):
    """Raised when analysis fails."""

    pass


class RankingError(F0tronError):
    """Raised when ranking algorithm fails."""

    pass


class OutputError(F0tronError):
    """Raised when output generation fails."""

    pass
