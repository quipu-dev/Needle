from typing import Protocol, Any, Union, Iterator, TypeVar, runtime_checkable

# T_co is covariant, meaning SemanticPointerProtocol can return subtypes of itself
T_Pointer = TypeVar("T_Pointer", bound="SemanticPointerProtocol", covariant=True)


@runtime_checkable
class SemanticPointerProtocol(Protocol[T_Pointer]):
    """
    Defines the contract for a Semantic Pointer (L).

    A Semantic Pointer is a recursive, immutable reference to a semantic location.
    It serves as the primary key for addressing resources in the Nexus.
    """
    # Iterating a single pointer yields itself (Iterator of 1 item)
    def __iter__(self) -> Iterator[T_Pointer]: ...

    def __getattr__(self, name: str) -> T_Pointer:
        """
        Creates a new pointer extended by the attribute name.
        Example: L.auth -> "auth"
        """
        ...

    def __str__(self) -> str:
        """
        Returns the fully qualified string representation of the pointer.
        Example: "auth.login.success"
        """
        ...

    def __hash__(self) -> int:
        """Pointers must be hashable to be used as dictionary keys."""
        ...

    def __eq__(self, other: Any) -> bool:
        """Pointers must be comparable with strings and other pointers."""
        ...

    def __add__(self, other: Any) -> T_Pointer:
        """
        Operator '+': Joins the pointer with a string or another pointer.
        Example: L.auth + "login" -> L.auth.login
        """
        ...

    def __truediv__(
        self, other: Union[str, "SemanticPointerProtocol"]
    ) -> T_Pointer:
        """
        Operator '/': Joins the pointer with a string or another pointer (path-like syntax).
        Example: L.auth / "login" -> L.auth.login
        """
        ...

    def __mul__(self, other: Any) -> "PointerSetProtocol":
        """
        Operator '*': Distributes the pointer over a set of suffixes, creating a PointerSet.
        Example: L.auth * {"read", "write"} -> {L.auth.read, L.auth.write}
        """
        ...

    def __getitem__(self, key: Any) -> Union[T_Pointer, "PointerSetProtocol"]: ...


@runtime_checkable
class PointerSetProtocol(Protocol):
    """
    Defines the contract for a set of Semantic Pointers (Ls).

    It represents a 'Semantic Domain' or 'Surface' rather than a single point.
    """
    def __iter__(self) -> Iterator[SemanticPointerProtocol]:
        """Iterating over the set yields individual SemanticPointers."""
        ...

    def __getattr__(self, name: str) -> "PointerSetProtocol": ...

    def __truediv__(
        self, other: Union[str, SemanticPointerProtocol]
    ) -> "PointerSetProtocol":
        """
        Operator '/': Broadcasts the join operation to all members of the set.
        Example: {L.a, L.b} / "end" -> {L.a.end, L.b.end}
        """
        ...

    def __or__(self, other: "PointerSetProtocol") -> "PointerSetProtocol":
        """Operator '|': Unions two PointerSets."""
        ...

    def __add__(
        self, other: Union[str, SemanticPointerProtocol]
    ) -> "PointerSetProtocol":
        """Operator '+': Broadcasts the add operation to all members."""
        ...

    def __mul__(self, other: Any) -> "PointerSetProtocol":
        """Operator '*': Broadcasts a cartesian product operation."""
        ...

    def __getitem__(self, key: Any) -> "PointerSetProtocol": ...


@runtime_checkable
class OperatorProtocol(Protocol):
    """
    The unified interface for all operators (Config, Factory, Executor).
    An operator is an object that is configured at initialization and
    generates a result when called.
    """
    def __call__(self, key: Any) -> Any:
        """
        Executes the operator's logic.

        For Config Operators: key=str, returns Any.
        For Factory Operators: key=SemanticPointer, returns Operator.
        For Executor Operators: key=SemanticPointer, returns str or None.
        """
        ...


@runtime_checkable
class RendererProtocol(Protocol):
    """Protocol for feedback rendering systems (CLI, TUI, Web, etc.)."""
    def render(self, message: str, level: str = "info", **kwargs: Any) -> None:
        """
        Render a pre-formatted message to the user.

        Args:
            message: The fully formatted string (templates resolved).
            level: The severity/channel (info, success, warning, error, debug).
            **kwargs: Extra context for specific renderers (e.g. TUI widgets).
        """
        ...
