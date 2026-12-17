from contextvars import ContextVar
from dataclasses import dataclass


@dataclass(frozen=True)
class TraceContext:
    trace_id: str
    span_id: str


current_trace_context: ContextVar[TraceContext | None] = ContextVar(
    "kworcs_trace_context",
    default=None,
)