"""Application exceptions: bad input, missing dependency, failed propagation."""


class InputError(ValueError):
    """Invalid user input or an unsafe request size."""


class DependencyError(RuntimeError):
    """The SGP4 dependency has not been installed."""


class PropagationError(RuntimeError):
    """SGP4 returned an error or non-finite state."""
