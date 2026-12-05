from typing import Set, Union, Any, Iterable, Callable, TYPE_CHECKING, cast
from needle.spec import PointerSetProtocol, SemanticPointerProtocol

if TYPE_CHECKING:
    from .core import SemanticPointer


class PointerSet(Set["SemanticPointer"], PointerSetProtocol):
    """
    A collection of Semantic Pointers that acts as a Monad.
    All operations are broadcasted to its members and results are auto-flattened.
    """
    def _broadcast(self, op: Callable[["SemanticPointer"], Any]) -> "PointerSet":
        """
        The core engine: Apply 'op' to each member.
        If the result is a set/iterable (dimension expansion), flatten it.
        Otherwise (position movement), just add it.
        """
        new_set = PointerSet()
        for p in self:
            res = op(p)
            # Flatten if the result is an iterable (but not a string/pointer itself)
            if isinstance(res, Iterable) and not isinstance(
                res, (str, bytes, SemanticPointerProtocol)
            ):
                # We assume the iterable contains SemanticPointers based on our algebra rules
                new_set.update(cast(Iterable["SemanticPointer"], res))
            else:
                # We assume the atomic result is a SemanticPointer
                # (since L * atom -> L, L + atom -> L, etc.)
                new_set.add(cast("SemanticPointer", res))
        return new_set

    def __getattr__(self, name: str) -> "PointerSet":
        return self._broadcast(lambda p: getattr(p, name))

    def __getitem__(self, key: Any) -> "PointerSet":
        return self._broadcast(lambda p: p[key])

    def __truediv__(self, other: Union[str, "SemanticPointerProtocol"]) -> "PointerSet":
        """
        Operator '/': Broadcasts the join operation to all members.

        {L.a, L.b} / "end" -> {L.a.end, L.b.end}
        """
        return self._broadcast(lambda p: p / other)

    def __add__(self, other: Union[str, "SemanticPointerProtocol"]) -> "PointerSet":
        """
        Operator '+': Broadcasts the add operation to all members.
        Same as __truediv__ but for '+' operator preference.
        """
        return self._broadcast(lambda p: p + other)

    def __mul__(self, other: Any) -> "PointerSet":
        """
        Operator '*': Cartesian Product composition.

        {L.a, L.b} * {"1", "2"} -> {L.a.1, L.a.2, L.b.1, L.b.2}
        """
        return self._broadcast(lambda p: p * other)
