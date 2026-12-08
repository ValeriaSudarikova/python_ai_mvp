from typing import Any, Literal
from pydantic import BaseModel, Field


class GenerateTaskRequest(BaseModel):
    topic: Literal["dicts_exceptions", "lists_functions"] = "dicts_exceptions"
    difficulty: Literal["easy", "medium", "hard"] = "medium"
    variant_index: int = Field(default=1, ge=1, le=100)
    custom_note: str = ""


class TestCase(BaseModel):
    id: int
    name: str
    kind: Literal["basic", "edge", "exception"]
    input_value: Any
    expected_output: Any


class TaskPayload(BaseModel):
    task_id: str
    topic: str
    difficulty: str
    title: str
    function_name: str
    statement: str
    starter_code: str
    tests: list[TestCase]


class CheckSolutionRequest(BaseModel):
    task_id: str
    code: str


class TestResult(BaseModel):
    test_id: int
    name: str
    passed: bool
    status: str
    actual: str | None = None
    expected: str


class CheckSolutionResponse(BaseModel):
    task_id: str
    passed_count: int
    total_count: int
    all_passed: bool
    results: list[TestResult]
    hint: str