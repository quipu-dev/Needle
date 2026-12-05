from typing import Any, Union, Iterable, Iterator, TYPE_CHECKING
from needle.spec import SemanticPointerProtocol, PointerSetProtocol

if TYPE_CHECKING:
    pass


class SemanticPointer(SemanticPointerProtocol):
    """
    Standard implementation of the Semantic Pointer (L).

    It represents a path in the semantic universe.
    Instances are immutable; operations return new instances.
    """
    __slots__ = ("_path",)

    def __init__(self, path: str = ""):
        # Internal storage of the dot-separated path
        self._path = path

    def __iter__(self) -> Iterator["SemanticPointer"]:
        """
        Yield self.
        This prevents Python from falling back to __getitem__ based iteration,
        which would cause an infinite loop (L[0], L[1]...) as we support L[Any].
        It also allows L to be treated as a unitary collection in loops.
        """
        yield self

    def __getattr__(self, name: str) -> "SemanticPointer":
        """
        Syntactic sugar for path extension via dot notation.
        L.auth.login -> SemanticPointer("auth.login")
        """
        new_path = f"{self._path}.{name}" if self._path else name
        return SemanticPointer(new_path)

    def __str__(self) -> str:
        return self._path

    def __repr__(self) -> str:
        return f"<L: '{self._path}'>" if self._path else "<L: (root)>"

    def __eq__(self, other: Any) -> bool:
        """
        Equality check. Supports string comparison for convenience.
        L.a == "a" is True.
        """
        if isinstance(other, SemanticPointer):
            return self._path == other._path
        return str(other) == self._path

    def __hash__(self) -> int:
        return hash(self._path)

    def _join(self, other: Union[str, "SemanticPointerProtocol"]) -> "SemanticPointer":
        """
        Internal helper to join current path with a suffix.
        Handles dot trimming to avoid double dots.
        """
        suffix = str(other).strip(".")
        if not suffix:
            return self

        new_path = f"{self._path}.{suffix}" if self._path else suffix
        return SemanticPointer(new_path)

    def _is_atomic(self, item: Any) -> bool:
        """Check if an item should be treated as a single path segment."""
        return isinstance(
            item, (str, bytes, SemanticPointerProtocol)
        ) or not isinstance(item, Iterable)

    def _recursive_flatten(self, item: Any) -> Iterable[Any]:
        """Yield atomic items from nested iterables."""
        if self._is_atomic(item):
            yield item
        else:
            for sub_item in item:
                yield from self._recursive_flatten(sub_item)

    def __mul__(self, other: Any) -> Union["SemanticPointer", "PointerSetProtocol"]:
        """
        The SSoT for composition.
        - If 'other' is atomic: Join it (Return SemanticPointer).
        - If 'other' is a container: Broadcast/Expand it (Return PointerSet).
        """
        # 1. Atomic Case
        if self._is_atomic(other):
            return self._join(str(other))

        # 2. Container Case (requires expansion)
        from . import PointerSet

        # Flatten deeply nested structures like [[[1, 2]]] -> 1, 2
        flat_items = list(self._recursive_flatten(other))

        # Note: Even if the container has 1 item (L * [1]), we return a PointerSet
        # to distinguish "User provided a list" vs "User provided an atom".
        return PointerSet(self._join(str(item)) for item in flat_items)

    # All other composition operators alias to __mul__
    def __add__(self, other: Any) -> Union["SemanticPointer", "PointerSetProtocol"]:
        """
        Operator '+': Concatenate semantics.
        L.error + 404 -> L.error.404
        """
        return self * other

    def __truediv__(self, other: Any) -> Union["SemanticPointer", "PointerSetProtocol"]:
        """
        Operator '/': Path-like composition.
        L.auth / "login" -> L.auth.login
        """
        return self * other

    def __getitem__(self, key: Any) -> Union["SemanticPointer", "PointerSetProtocol"]:
        """
        Operator '[]': Index-based composition for non-identifier keys.
        L.errors[404] -> L.errors.404
        """
        return self * key
