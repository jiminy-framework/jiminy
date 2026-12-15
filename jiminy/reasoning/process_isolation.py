## @file process_isolation.py
## @brief Optional process-based isolation for expensive reasoning (Phase VI-B VIB-19).

"""Process-based isolation for CPU-intensive reasoning.

Python threads do not provide CPU parallelism for pure-Python workloads because
of the global interpreter lock.  This module provides an optional worker-process
primitive so an expensive reasoning call can run outside the ROS 2 executor or
the caller's thread.

Guarantees and limitations
--------------------------
- The worker runs in a separate process and is terminated on timeout.
- ``spawn`` is the default start method so the primitive is portable; callables
  and arguments must therefore be picklable.
- Termination is forceful on timeout (``terminate`` then ``kill``); it is not a
  cooperative cancellation mechanism.
- This is not a hard real-time facility and does not make reasoning real-time.
- Process startup overhead is non-trivial; use it only for expensive operations.
"""

from __future__ import annotations

import multiprocessing
from typing import Any, Callable, Mapping, Optional, Sequence, Tuple


class ProcessIsolationError(RuntimeError):
    """Raised when the isolated worker reports an exception."""


class ProcessTimeout(ProcessIsolationError):
    """Raised when the isolated worker exceeds the explicit timeout."""


def _worker(queue: Any, function: Callable[..., Any], args: Sequence[Any], kwargs: Mapping[str, Any]) -> None:
    try:
        queue.put(("ok", function(*args, **dict(kwargs))))
    except BaseException as exc:  # noqa: BLE001 - report, do not hide
        queue.put(("error", f"{type(exc).__name__}: {exc}"))


def run_in_process(
    function: Callable[..., Any],
    args: Sequence[Any] = (),
    kwargs: Optional[Mapping[str, Any]] = None,
    *,
    timeout: Optional[float] = None,
    start_method: str = "spawn",
) -> Any:
    """Run ``function(*args, **kwargs)`` in an isolated worker process.

    Raises :class:`ProcessTimeout` when ``timeout`` is exceeded and
    :class:`ProcessIsolationError` when the worker raises.
    """
    context = multiprocessing.get_context(start_method)
    queue = context.Queue()
    process = context.Process(
        target=_worker,
        args=(queue, function, tuple(args), dict(kwargs or {})),
        daemon=True,
    )
    process.start()
    try:
        try:
            if timeout is None:
                status, payload = queue.get()
            else:
                status, payload = queue.get(timeout=timeout)
        except Exception as exc:  # queue.Empty
            if type(exc).__name__ == "Empty":
                process.terminate()
                process.join(timeout=2.0)
                if process.is_alive():
                    process.kill()
                    process.join(timeout=2.0)
                raise ProcessTimeout(
                    f"isolated reasoning exceeded the {timeout}s timeout"
                ) from exc
            raise
        finally:
            process.join(timeout=2.0)
            if process.is_alive():
                process.terminate()
                process.join(timeout=2.0)
    finally:
        if process.is_alive():  # pragma: no cover - defensive
            process.kill()
            process.join(timeout=2.0)
    if status == "error":
        raise ProcessIsolationError(str(payload))
    return payload
