
from dataclasses import dataclass, field
from typing import Any, Callable
from datetime import datetime, timezone
from uuid import uuid4
from time import monotonic


@dataclass
class TaskResult:
    task_id: str
    task_name: str
    status: str = "pending"
    data: Any = None
    error: str = ""
    steps: list = field(default_factory=list)
    created_at: str = field(
        default_factory=lambda: datetime.now(
            timezone.utc
        ).isoformat()
    )
    duration_ms: float = 0

    def to_dict(self):
        return {
            "task_id": self.task_id,
            "task_name": self.task_name,
            "status": self.status,
            "data": self.data,
            "error": self.error,
            "steps": self.steps,
            "created_at": self.created_at,
            "duration_ms": self.duration_ms
        }


class TaskExecutor:

    def execute(
        self,
        task_name: str,
        handler: Callable,
        **kwargs
    ) -> TaskResult:

        task = TaskResult(
            task_id=str(uuid4()),
            task_name=task_name
        )

        started = monotonic()

        task.status = "running"

        print(
            f"[Task Executor] Started: "
            f"{task.task_name} | {task.task_id}",
            flush=True
        )

        try:
            task.steps.append({
                "step": "execute_handler",
                "status": "running"
            })

            task.data = handler(**kwargs)

            task.steps[-1]["status"] = "completed"

            task.status = "completed"

        except Exception as error:

            task.status = "failed"
            task.error = type(error).__name__

            if task.steps:
                task.steps[-1]["status"] = "failed"

            print(
                f"[Task Executor] Error: "
                f"{task.error}",
                flush=True
            )

        finally:

            task.duration_ms = round(
                (monotonic() - started) * 1000,
                2
            )

            print(
                f"[Task Executor] Finished: "
                f"{task.task_name} | "
                f"{task.status} | "
                f"{task.duration_ms} ms",
                flush=True
            )

        return task


task_executor = TaskExecutor()
