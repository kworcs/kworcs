import logging
import time
import uuid

from contextlib import contextmanager
from dataclasses import dataclass, field
from threading import Lock
from typing import Any, Iterator

from kworcs.infrastructure.tracing.TraceContext import (
    TraceContext,
    current_trace_context,
)


@dataclass
class SpanRecord:
    trace_id: str
    span_id: str
    parent_span_id: str | None
    sequence: int
    name: str
    kind: str
    started_at_ns: int
    attributes: dict[str, Any] = field(default_factory=dict)
    ended_at_ns: int | None = None
    status: str = "running"
    exception_type: str | None = None
    exception_message: str | None = None


@dataclass
class EventRecord:
    trace_id: str
    event_id: str
    event_type: str
    publisher_span_id: str | None
    sequence: int


class TraceRecorder:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self._lock = Lock()
        self._sequence = 0
        self._spans: list[SpanRecord] = []
        self._events: list[EventRecord] = []

    def _next_sequence(self) -> int:
        with self._lock:
            self._sequence += 1
            return self._sequence

    @contextmanager
    def span(
        self,
        name: str,
        kind: str,
        attributes: dict[str, Any] | None = None,
    ) -> Iterator[SpanRecord]:
        parent_context = current_trace_context.get()

        # If there is no active trace, this span starts a new trace.
        trace_id = (
            parent_context.trace_id
            if parent_context is not None
            else uuid.uuid4().hex
        )

        span = SpanRecord(
            trace_id=trace_id,
            span_id=uuid.uuid4().hex,
            parent_span_id=(
                parent_context.span_id
                if parent_context is not None
                else None
            ),
            sequence=self._next_sequence(),
            name=name,
            kind=kind,
            started_at_ns=time.monotonic_ns(),
            attributes=dict(attributes or {}),
        )

        with self._lock:
            self._spans.append(span)

        token = current_trace_context.set(
            TraceContext(
                trace_id=span.trace_id,
                span_id=span.span_id,
            )
        )

        try:
            yield span
        except Exception as exception:
            span.status = "error"
            span.exception_type = type(exception).__name__
            span.exception_message = str(exception)
            raise
        else:
            span.status = "ok"
        finally:
            span.ended_at_ns = time.monotonic_ns()
            current_trace_context.reset(token)

    def record_event(
        self,
        event_type: str,
        publisher_span_id: str | None,
    ) -> EventRecord:
        context = current_trace_context.get()

        event = EventRecord(
            trace_id=(
                context.trace_id
                if context is not None
                else uuid.uuid4().hex
            ),
            event_id=uuid.uuid4().hex,
            event_type=event_type,
            publisher_span_id=publisher_span_id,
            sequence=self._next_sequence(),
        )

        with self._lock:
            self._events.append(event)

        return event

    def get_spans(self) -> list[SpanRecord]:
        with self._lock:
            return list(self._spans)

    def get_events(self) -> list[EventRecord]:
        with self._lock:
            return list(self._events)