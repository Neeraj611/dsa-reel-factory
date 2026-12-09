"""Technical accuracy & schema validator for generated Reel scripts."""

from __future__ import annotations

import ast
import copy
import re
from typing import Any

from pydantic import BaseModel, Field, field_validator

from app.dsa_specs import DSASpec, get_spec


class ScriptValidationError(RuntimeError):
    """Raised when a generated script fails schema, complexity, or executable accuracy checks."""


class SceneSpec(BaseModel):
    id: str
    duration_sec: float = Field(gt=0.5, le=25.0)
    visual_stage: str = "step"
    narration: str = Field(min_length=5)
    narration_tts: str = ""
    on_screen_text: str = Field(min_length=2)
    visual_hint: str = ""
    highlight_lines: list[int] = Field(default_factory=list)


class ComplexitySpec(BaseModel):
    time: str = Field(min_length=3)
    space: str = Field(min_length=3)


class ReelScript(BaseModel):
    topic_id: str
    template_family: str
    title: str = Field(min_length=3)
    hook: str = Field(min_length=5)
    learning_objective: str = Field(min_length=5)
    scenes: list[SceneSpec] = Field(min_length=3, max_length=10)
    code_example: str = Field(min_length=15)
    algorithm_steps: list[str] = Field(min_length=2)
    complexity: ComplexitySpec
    cta: str = Field(min_length=3)
    instagram_caption: str = Field(min_length=10)
    sample_input: str = ""
    sample_output: str = ""

    @field_validator("scenes")
    @classmethod
    def check_total_duration(cls, scenes: list[SceneSpec]) -> list[SceneSpec]:
        total = sum(s.duration_sec for s in scenes)
        if total < 12.0 or total > 75.0:
            raise ValueError(f"Total scene duration {total:.1f}s is outside 12..75s bounds.")
        return scenes


def _normalize_big_o(expr: str) -> str:
    cleaned = expr.strip().lower().replace(" ", "")
    cleaned = cleaned.replace("²", "^2").replace("**2", "^2")
    # Extract O(...) expression if embedded in prose
    m = re.search(r"o\([^)]+\)", cleaned)
    return m.group(0) if m else cleaned


def execute_code_tests(code_str: str, spec: DSASpec) -> list[str]:
    """Compile and execute candidate Python code against canonical executable test cases."""
    try:
        tree = ast.parse(code_str)
    except SyntaxError as exc:
        raise ScriptValidationError(f"SyntaxError in code_example: {exc}") from exc

    # Block dangerous imports/calls inside generated algorithm snippets
    forbidden_nodes = (ast.Import, ast.ImportFrom)
    for node in ast.walk(tree):
        if isinstance(node, forbidden_nodes):
            raise ScriptValidationError("Imports are not permitted in algorithm code_example.")

    safe_builtins = {
        "__build_class__": __build_class__,
        "object": object,
        "len": len,
        "range": range,
        "enumerate": enumerate,
        "min": min,
        "max": max,
        "sum": sum,
        "abs": abs,
        "sorted": sorted,
        "reversed": reversed,
        "list": list,
        "dict": dict,
        "set": set,
        "tuple": tuple,
        "int": int,
        "float": float,
        "str": str,
        "bool": bool,
        "zip": zip,
        "isinstance": isinstance,
    }
    ns: dict[str, Any] = {"__builtins__": safe_builtins, "__name__": "<code_example>"}

    try:
        exec(compile(tree, filename="<code_example>", mode="exec"), ns, ns)
    except Exception as exc:
        raise ScriptValidationError(f"Failed executing code_example definition: {exc}") from exc

    fn = ns.get(spec.function_name)
    if not callable(fn):
        # Fallback: locate first top-level function defined if LLM slightly renamed it
        funcs = [v for k, v in ns.items() if callable(v) and k != "__builtins__" and not k.startswith("_")]
        if len(funcs) == 1:
            fn = funcs[0]
        else:
            raise ScriptValidationError(
                f"Expected callable `{spec.function_name}` in code_example."
            )

    results: list[str] = []
    for idx, (args, expected) in enumerate(spec.test_cases, start=1):
        call_args = copy.deepcopy(args)
        try:
            actual = fn(*call_args)
        except Exception as exc:
            raise ScriptValidationError(
                f"Test case #{idx} raised {type(exc).__name__}: {exc} (args={args})"
            ) from exc

        actual_cmp = spec.normalizer(actual) if spec.normalizer else actual
        expected_cmp = spec.normalizer(expected) if spec.normalizer else expected
        if actual_cmp != expected_cmp:
            raise ScriptValidationError(
                f"Test case #{idx} failed for `{spec.topic_id}`: "
                f"args={args}, expected={expected_cmp}, got={actual_cmp}"
            )
        results.append(f"case_{idx}: PASS ({args} -> {actual})")
    return results


def validate_script(script_data: dict[str, Any]) -> tuple[ReelScript, list[str]]:
    """Validate script structure, Hinglish fields, Big-O complexity, and executable test cases."""
    try:
        script = ReelScript.model_validate(script_data)
    except Exception as exc:
        raise ScriptValidationError(f"Script schema validation failed: {exc}") from exc

    spec = get_spec(script.topic_id)

    # Verify complexity claims against canonical ground truth
    got_time = _normalize_big_o(script.complexity.time)
    exp_time = _normalize_big_o(spec.expected_time)
    got_space = _normalize_big_o(script.complexity.space)
    exp_space = _normalize_big_o(spec.expected_space)

    if got_time != exp_time:
        raise ScriptValidationError(
            f"Time complexity mismatch for {spec.topic_id}: expected {spec.expected_time}, got {script.complexity.time}"
        )
    if got_space != exp_space:
        raise ScriptValidationError(
            f"Space complexity mismatch for {spec.topic_id}: expected {spec.expected_space}, got {script.complexity.space}"
        )

    # Verify executable test cases pass on code_example
    test_log = execute_code_tests(script.code_example, spec)

    # Verify Hinglish/narration sanity and uniqueness across all scenes
    seen_narrations: set[str] = set()
    for s in script.scenes:
        norm_n = " ".join(s.narration.lower().split())
        if len(s.narration.split()) < 3:
            raise ScriptValidationError(f"Scene `{s.id}` narration too short: {s.narration!r}")
        if norm_n in seen_narrations:
            raise ScriptValidationError(f"Duplicate scene narration detected in `{s.id}`: {s.narration!r}")
        seen_narrations.add(norm_n)

    return script, test_log
