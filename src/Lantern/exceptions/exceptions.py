# ruff: noqa: N999


class LanternError(Exception):
    """Base class for errors raised by Lantern."""


class DocumentLoadError(LanternError, ValueError):
    """Raised when a source cannot be loaded as a document."""


class DocumentNotFoundError(FileNotFoundError, LanternError):
    """Raised when a document source does not exist."""


class UnsupportedDocumentTypeError(DocumentLoadError):
    """Raised when a document's file type is not supported."""


class EmptyDocumentError(LanternError, ValueError):
    """Raised when an operation requires chunks but none are available."""


class EmbeddingError(LanternError):
    """Base class for embedding-related errors."""


class InvalidQueryError(EmbeddingError, ValueError):
    """Raised when a query cannot be embedded because it is blank."""
