import json
from pathlib import Path
from typing import Any, Literal
from pydantic import BaseModel, Field


from enum import Enum


class TaskCategory(str, Enum):
    DEFINITION_TO_USAGE = "definition_to_usage"
    USAGE_TO_DEFINITION = "usage_to_definition"
    PARTIAL_NAME_RECOVERY = "partial_name_recovery"
    CROSS_FILE_TRACING = "cross_file_tracing"
    ALIAS_INDIRECTION = "alias_indirection"


class EvaluationMode(str, Enum):
    PATH_LINE_MATCH = "path_line_match"
    SET_MATCH = "set_match"
    TRACE_MATCH = "trace_match"
    SEMANTIC_SLOT_MATCH = "semantic_slot_match"


class Location(BaseModel):
    path: str
    line_start: int
    line_end: int | None = None
    role: str | None = None


class ExpectedAnswer(BaseModel):
    definitions: list[Location] = Field(default_factory=list)
    usages: list[Location] = Field(default_factory=list)
    acceptable_alternates: list[Location] = Field(default_factory=list)
    endpoints: list[Location] = Field(default_factory=list)


class Evaluation(BaseModel):
    mode: EvaluationMode
    required: list[str] = Field(default_factory=list)


class Task(BaseModel):
    task_id: str
    repo_id: str
    category: TaskCategory
    question: str
    expected_answer: ExpectedAnswer
    evaluation: Evaluation


class AnswerDefinition(BaseModel):
    path: str
    line: int


class AnswerUsage(BaseModel):
    path: str
    line: int
    role: str | None = None


class AnswerTrace(BaseModel):
    nodes: list[dict[str, Any]]
    path: list[str]


class AnswerSemanticSlot(BaseModel):
    slots: dict[str, Any]


class AgentAnswer(BaseModel):
    task_id: str
    definitions: list[AnswerDefinition] = Field(default_factory=list)
    usages: list[AnswerUsage] = Field(default_factory=list)
    trace: AnswerTrace | None = None
    slots: dict[str, Any] = Field(default_factory=dict)
    notes: str | None = None


class RunRecord(BaseModel):
    run_id: str
    task_id: str
    repo_id: str
    arm: str
    status: Literal["completed", "failed", "timeout"]
    success: bool
    score: float
    input_tokens: int
    output_tokens: int
    billable_tokens: int
    model_cost: float
    wall_time_ms: int
    tool_time_ms: int
    tool_calls: int
    search_calls: int
    exact_search_calls: int
    fuzzy_search_calls: int
    files_opened: int
    lines_read: int
    first_hit_time_ms: int | None = None
    wrong_candidate_corrections: int = 0
    answer_json: dict[str, Any] | None = None


class CodefindResult(BaseModel):
    rank: int
    score: float
    match_type: str
    path: str
    line: int
    symbol: str | None = None
    preview: str


class CodefindOutput(BaseModel):
    query: str
    kind: str
    results: list[CodefindResult]


class PricingModel(BaseModel):
    input_rate: float
    output_rate: float
    machine_rate: float | None = None

    def compute(self, input_tokens: int, output_tokens: int) -> float:
        return input_tokens * self.input_rate + output_tokens * self.output_rate


def load_tasks(path: Path) -> list[Task]:
    with open(path) as f:
        data = json.load(f)
    if isinstance(data, list):
        return [Task(**item) for item in data]
    return [Task(**data)]


def load_run_records(path: Path) -> list[RunRecord]:
    records = []
    with open(path) as f:
        for line in f:
            records.append(RunRecord(**json.loads(line)))
    return records


def save_run_record(path: Path, record: RunRecord) -> None:
    with open(path, "a") as f:
        f.write(record.model_dump_json() + "\n")


def validate_task(task: dict) -> tuple[bool, list[str]]:
    errors = []
    required = [
        "task_id",
        "repo_id",
        "category",
        "question",
        "expected_answer",
        "evaluation",
    ]
    for field in required:
        if field not in task:
            errors.append(f"Missing required field: {field}")

    if "category" in task:
        valid = [c.value for c in TaskCategory]
        if task["category"] not in valid:
            errors.append(f"Invalid category: {task['category']}")

    if "evaluation" in task:
        if "mode" in task["evaluation"]:
            valid = [e.value for e in EvaluationMode]
            if task["evaluation"]["mode"] not in valid:
                errors.append(f"Invalid evaluation mode: {task['evaluation']['mode']}")

    return len(errors) == 0, errors
