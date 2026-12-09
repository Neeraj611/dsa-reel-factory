"""Prompt parser extracting DSA topic, template family, duration, style, and theme."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

TemplateFamily = Literal[
    "hashmap",
    "arrays",
    "binary_search",
    "sorting",
    "recursion",
    "linked_list",
    "stack_queue",
]


@dataclass(frozen=True)
class ParsedPrompt:
    raw_prompt: str
    topic_id: str
    topic_name: str
    template_family: TemplateFamily
    target_duration_sec: int
    language_style: str
    audience_level: str
    visual_theme: str


# Mapping of keyword patterns -> (topic_id, topic_name, template_family)
TOPIC_RULES: list[tuple[tuple[str, ...], str, str, TemplateFamily]] = [
    (("two sum", "2sum", "2 sum", "pair sum"), "two_sum", "Two Sum (HashMap)", "hashmap"),
    (("hashmap", "hash map", "hash table", "dictionary", "frequency"), "hashmap_intro", "HashMap Frequency Lookup", "hashmap"),
    (("binary search", "lower bound", "upper bound", "sorted search"), "binary_search", "Binary Search", "binary_search"),
    (("bubble sort", "insertion sort", "merge sort", "quick sort", "sorting", "sort array"), "sorting", "Sorting Algorithm", "sorting"),
    (("recursion", "recursive", "factorial", "fibonacci", "call stack"), "recursion", "Recursion & Call Stack", "recursion"),
    (("linked list", "reverse list", "cycle detection", "fast slow"), "linked_list", "Reverse Linked List", "linked_list"),
    (("stack", "queue", "parentheses", "valid parentheses", "lifo", "fifo"), "stack_queue", "Valid Parentheses (Stack)", "stack_queue"),
    (("kadane", "max subarray", "maximum subarray", "sliding window", "two pointer", "array"), "arrays", "Maximum Subarray (Kadane's)", "arrays"),
]


def parse_prompt(
    prompt: str,
    duration_override: int | None = None,
    language_style: str | None = None,
    visual_theme: str | None = None,
) -> ParsedPrompt:
    """Parse a natural-language DSA Reel prompt into structured generation parameters."""
    text = prompt.strip()
    if not text:
        raise ValueError("Prompt cannot be empty.")

    lower = text.lower()

    topic_id = "two_sum"
    topic_name = "Two Sum (HashMap)"
    template_family: TemplateFamily = "hashmap"

    # Prioritize specific algorithm matches; note Two Sum + HashMap resolves to two_sum/hashmap
    for keywords, tid, tname, family in TOPIC_RULES:
        if any(kw in lower for kw in keywords):
            topic_id, topic_name, template_family = tid, tname, family
            break

    # Extract duration in seconds (default 45s, clamped to 20..60s)
    detected_duration = 45
    dur_match = re.search(r"(\d{2,3})\s*(?:sec|secs|second|seconds|s\b)", lower)
    if dur_match:
        detected_duration = int(dur_match.group(1))
    target_duration = duration_override if duration_override is not None else detected_duration
    target_duration = max(20, min(60, target_duration))

    # Language style
    if language_style:
        lang = language_style.strip().lower()
    elif "english" in lower and "hinglish" not in lower and "hindi" not in lower:
        lang = "english"
    else:
        lang = "hinglish"

    # Audience level
    if "advanced" in lower or "interview" in lower:
        level = "intermediate"
    else:
        level = "beginner"

    # Visual theme
    theme = (visual_theme or "dark_neon").strip().lower()
    if theme not in {"dark_neon", "midnight_code", "dracula"}:
        theme = "dark_neon"

    return ParsedPrompt(
        raw_prompt=text,
        topic_id=topic_id,
        topic_name=topic_name,
        template_family=template_family,
        target_duration_sec=target_duration,
        language_style=lang,
        audience_level=level,
        visual_theme=theme,
    )
