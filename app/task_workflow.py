
from uuid import uuid4
from time import monotonic

from app.tool_registry import tool_registry


class TaskWorkflow:

    def execute_drug_query(self, user_input: str):

        started = monotonic()

        workflow = {
            "workflow_id": str(uuid4()),
            "workflow_name": "drug_query",
            "status": "running",
            "steps": [],
            "data": None,
            "error": "",
            "duration_ms": 0
        }

        def finish(status, data=None, error=""):

            workflow["status"] = status
            workflow["data"] = data
            workflow["error"] = error

            workflow["duration_ms"] = round(
                (monotonic() - started) * 1000,
                2
            )

            print(
                f"[Task Workflow] Finished: "
                f"{status} | "
                f"{workflow['duration_ms']} ms",
                flush=True
            )

            return workflow

        def run_step(tool_name, **kwargs):

            result = tool_registry.execute(
                tool_name,
                **kwargs
            )

            workflow["steps"].append({
                "tool": tool_name,
                "task_id": result.task_id,
                "status": result.status,
                "error": result.error,
                "duration_ms": result.duration_ms
            })

            return result

        print(
            "[Task Workflow] Started: drug_query",
            flush=True
        )

        try:

            # Step 1: Drug name validation

            name_result = run_step(
                "validate_drug_name",
                user_input=user_input
            )

            if name_result.status != "completed":
                return finish(
                    "failed",
                    error="drug_name_validation_failed"
                )

            validation = name_result.data

            if not isinstance(validation, dict):
                return finish(
                    "failed",
                    error="invalid_validation_result"
                )

            validation_status = validation.get("status")

            if validation_status in (
                "confirmation_required",
                "ambiguous"
            ):
                return finish(
                    "confirmation_required",
                    data=validation
                )

            if validation_status == "not_found":
                return finish(
                    "not_found",
                    data=validation
                )

            if validation_status != "exact":
                return finish(
                    "failed",
                    error="drug_name_not_verified"
                )

            drug_name = validation.get("drug_name")

            if not isinstance(drug_name, str) or not drug_name.strip():
                return finish(
                    "failed",
                    error="missing_drug_name"
                )

            # Step 2: Retrieve verified source

            source_result = run_step(
                "search_openfda_drug",
                drug_name=drug_name
            )

            if source_result.status != "completed":
                return finish(
                    "failed",
                    error="source_query_failed"
                )

            drug_data = source_result.data

            if not drug_data:
                return finish(
                    "unverified",
                    error="no_verified_source"
                )

            if not isinstance(drug_data, dict):
                return finish(
                    "failed",
                    error="invalid_source_result"
                )

            # Step 3: Ingredient safety validation

            safety_result = run_step(
                "validate_ingredients",
                expected_ingredients=[drug_name],
                source_ingredients=drug_data.get(
                    "active_ingredients", []
                )
            )

            if safety_result.status != "completed":
                return finish(
                    "failed",
                    error="ingredient_validation_failed"
                )

            safety = safety_result.data

            if not isinstance(safety, dict):
                return finish(
                    "failed",
                    error="invalid_safety_result"
                )

            if (
                safety.get("status") != "matched"
                or safety.get("safe_to_use") is not True
            ):
                return finish(
                    "unverified",
                    error="ingredient_mismatch"
                )

            drug_data = dict(drug_data)
            drug_data["validation"] = safety

            return finish(
                "completed",
                data={
                    "drug_name": drug_name,
                    "drug_data": drug_data,
                    "ingredient_validation": safety
                }
            )

        except Exception as error:

            return finish(
                "failed",
                error=type(error).__name__
            )


task_workflow = TaskWorkflow()
