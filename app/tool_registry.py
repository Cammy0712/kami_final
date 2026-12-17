
from dataclasses import dataclass
from typing import Callable
from inspect import signature

from app.task_executor import task_executor
from app.tools.drug_validator import validate_drug_name
from app.tools.drug_safety_validator import validate_ingredients
from app.openfda_client import search_openfda_drug


@dataclass
class ToolDefinition:
    name: str
    description: str
    handler: Callable
    category: str


class ToolRegistry:

    def __init__(self):
        self._tools = {}

    def register(
        self,
        name: str,
        description: str,
        handler: Callable,
        category: str = "general"
    ):

        if not callable(handler):
            raise TypeError("Tool handler must be callable")

        if name in self._tools:
            raise ValueError(
                f"Tool already registered: {name}"
            )

        self._tools[name] = ToolDefinition(
            name=name,
            description=description,
            handler=handler,
            category=category
        )

        print(
            f"[Tool Registry] Registered: {name}",
            flush=True
        )

    def get_tool(self, name: str):

        if name not in self._tools:
            raise KeyError(
                f"Unknown tool: {name}"
            )

        return self._tools[name]

    def has_tool(self, name: str) -> bool:
        return name in self._tools

    def list_tools(self):

        return [
            {
                "name": tool.name,
                "description": tool.description,
                "category": tool.category,
                "parameters": str(
                    signature(tool.handler)
                )
            }
            for tool in self._tools.values()
        ]

    def execute(self, name: str, **kwargs):

        def run_tool():

            tool = self.get_tool(name)

            signature(tool.handler).bind(**kwargs)

            return tool.handler(**kwargs)

        return task_executor.execute(
            task_name=name,
            handler=run_tool
        )


tool_registry = ToolRegistry()


tool_registry.register(
    name="validate_drug_name",
    description="驗證藥品名稱並提供相似候選藥品",
    handler=validate_drug_name,
    category="drug"
)


tool_registry.register(
    name="validate_ingredients",
    description="驗證藥品有效成分是否一致",
    handler=validate_ingredients,
    category="safety"
)


tool_registry.register(
    name="search_openfda_drug",
    description="查詢並驗證 OpenFDA 藥品資料",
    handler=search_openfda_drug,
    category="drug"
)
