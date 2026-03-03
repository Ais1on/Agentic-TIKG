from __future__ import annotations

from typing import Callable, TypeVar

F = TypeVar("F", bound=Callable)

try:
    from langchain_core.tools import tool as lc_tool
except ImportError:

    def tool(*_args, **_kwargs):  # type: ignore
        def wrapper(fn: F) -> F:
            return fn

        return wrapper

else:

    def tool(*args, **kwargs):  # type: ignore
        return lc_tool(*args, **kwargs)
