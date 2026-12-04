from contextvars import ContextVar


source_path = ContextVar("source_path", default=None)


class CompileError(Exception):
    """A source error with an optional Python location."""

    def __init__(self, message: str, node=None):
        if node is not None and hasattr(node, "lineno"):
            path = getattr(node, "source_path", None) or source_path.get()
            prefix = f"{path}:" if path else "line "
            message = f"{prefix}{node.lineno}:{getattr(node, 'col_offset', 0) + 1}: {message}"
        super().__init__(message)

