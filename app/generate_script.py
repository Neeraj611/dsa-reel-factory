"""Local CPU script generator using Qwen2.5-1.5B-Instruct GGUF grounded in DSA specs."""

from __future__ import annotations

import json
import os
import re
from typing import Any

from app.config import get_qwen_model_path
from app.dsa_specs import DSASpec, get_spec
from app.prompt_parser import ParsedPrompt


def _build_default_scenes(parsed: ParsedPrompt, spec: DSASpec) -> list[dict[str, Any]]:
    """Topic-tailored Hinglish scene blueprints scaled to target duration."""
    d = float(parsed.target_duration_sec)
    # Weights sum to 1.0 across 5 crisp Reel scenes
    weights = [0.14, 0.22, 0.28, 0.22, 0.14]
    durs = [round(max(3.0, d * w), 1) for w in weights]

    if spec.topic_id == "two_sum":
        blueprints = [
            (
                "hook",
                "Guys, interviews mein Two Sum sabse zyada poocha jaata hai! Brute force skip karo, O(n) trick dekho.",
                "Two Sum in O(n)!",
                "Show title banner + array [2, 7, 11, 15] and Target = 9",
                [1],
            ),
            (
                "problem",
                "Humare paas array hai 2, 7, 11, 15 aur target hai 9. Hume do indices return karne hain jinka sum 9 ho.",
                "Input: [2,7,11,15], Target=9",
                "Highlight pair 2 + 7 = 9 -> indices [0, 1]",
                [1, 2],
            ),
            (
                "intuition",
                "Ek empty HashMap `seen` lo. Har element pe complement nikalo: target minus current. 9 minus 2 equals 7, map mein nahi hai toh 2 ko store karo.",
                "complement = target - num",
                "Animate i=0 (2 -> map), then i=1 (9-7=2 found in map!)",
                [3, 4, 5, 7],
            ),
            (
                "code",
                "Next step pe 7 aaya. 9 minus 7 equals 2, aur 2 map mein index 0 pe mil gaya! Seedha return karo 0 aur 1.",
                "Found! Return [0, 1]",
                "Highlight return [seen[comp], i] in code panel",
                [5, 6],
            ),
            (
                "complexity",
                "Single loop chala toh Time O(n) aur HashMap ke liye Space O(n). Reel save karo aur follow karo daily DSA ke liye!",
                "Time: O(n) | Space: O(n)",
                "Show complexity badges + CTA",
                [],
            ),
        ]
    elif spec.topic_id == "binary_search":
        blueprints = [
            (
                "hook",
                "Sorted array mein element dhundhna hai? Linear scan mat karo, Binary Search se log n mein solve karo!",
                "Binary Search: O(log n)",
                "Show sorted array and halving arrows",
                [1],
            ),
            (
                "problem",
                "Humare paas sorted array hai aur target 23 find karna hai. Left pointer zero pe aur right end pe rakho.",
                "L = 0, R = n - 1",
                "Place L and R pointers at ends",
                [2],
            ),
            (
                "intuition",
                "Har step pe mid index nikalo. Agar mid value chhoti hai target se, toh poora left half discard karke left ko mid plus 1 le jao.",
                "mid = (L + R) // 2",
                "Animate mid check and discarding left half",
                [4, 7, 8],
            ),
            (
                "code",
                "Agle step pe mid seedha 23 pe hit karta hai! Match milte hi index 5 return kar do.",
                "nums[mid] == 23 -> Index 5!",
                "Highlight match condition and return mid",
                [5, 6],
            ),
            (
                "complexity",
                "Har step pe search space half hota hai, isliye Time O(log n) aur Space O(1). Save karo interview prep ke liye!",
                "Time: O(log n) | Space: O(1)",
                "Complexity badges + CTA",
                [],
            ),
        ]
    elif spec.topic_id == "arrays":
        blueprints = [
            (
                "hook",
                "Maximum Subarray sum O(n) mein kaise nikaalein? Kadane's Algorithm sirf 4 lines ka jaadu hai!",
                "Kadane's Algorithm O(n)",
                "Highlight subarray window over array",
                [1],
            ),
            (
                "problem",
                "Array mein negative numbers bhi hain. Hume wo contiguous subarray chahiye jiska sum sabse bada ho.",
                "Find Max Contiguous Sum",
                "Show mixed positive/negative array",
                [2],
            ),
            (
                "intuition",
                "Har element pe ek simple choice: pichhle sum mein add karein ya naya subarray yahin se start karein. Agar pichhla sum negative ho toh drop kar do!",
                "curr = max(num, curr + num)",
                "Animate curr_sum & best_sum updating",
                [3, 4],
            ),
            (
                "code",
                "Saath hi best_sum ko update karte raho. Subarray 4, -1, 2, 1 se hume maximum sum 6 mil jaata hai!",
                "Max Sum = 6 ([4,-1,2,1])",
                "Highlight winning subarray [4,-1,2,1]",
                [5, 6],
            ),
            (
                "complexity",
                "Sirf ek pass mein Time O(n) aur Space O(1). Follow karo aise hi crisp DSA shorts ke liye!",
                "Time: O(n) | Space: O(1)",
                "Complexity badges + CTA",
                [],
            ),
        ]
    elif spec.topic_id == "sorting":
        blueprints = [
            (
                "hook",
                "Bubble Sort kaise kaam karta hai? 30 seconds mein visual animation ke saath samjho!",
                "Bubble Sort Visualized",
                "Show unsorted bars [5, 1, 4, 2, 8]",
                [1],
            ),
            (
                "problem",
                "Humare paas unsorted array 5, 1, 4, 2, 8 hai. Hume ise ascending order mein sort karna hai.",
                "Input: [5, 1, 4, 2, 8]",
                "Highlight adjacent pair comparison",
                [2, 3],
            ),
            (
                "intuition",
                "Adjacent elements compare karo: agar left bada hai right se toh swap! Har pass mein sabse bada number end mein bubble ho jaata hai.",
                "if arr[j] > arr[j+1]: swap",
                "Animate swapping bars",
                [6, 7, 8],
            ),
            (
                "code",
                "Agar kisi pass mein zero swaps hon, toh swapped flag se loop wahin break kar do!",
                "Early Exit Optimization",
                "Highlight sorted array [1, 2, 4, 5, 8]",
                [10, 11],
            ),
            (
                "complexity",
                "Worst case Time O(n^2) aur in-place Space O(1). Reel save karo aur doston ke saath share karo!",
                "Time: O(n^2) | Space: O(1)",
                "Complexity badges + CTA",
                [],
            ),
        ]
    elif spec.topic_id == "recursion":
        blueprints = [
            (
                "hook",
                "Recursion confuse karta hai? Aaj call stack ko live stack hota hua dekho!",
                "Recursion Call Stack",
                "Show factorial(4) call stack",
                [1],
            ),
            (
                "problem",
                "Hume factorial of 4 calculate karna hai. Har function call apne se chhote subproblem ko call karta hai.",
                "factorial(4) = 4 * fact(3)",
                "Push stack frames 4 -> 3 -> 2 -> 1",
                [4],
            ),
            (
                "intuition",
                "Base case n less than or equal to 1 pe rukte hain aur 1 return hota hai. Yahan infinite loop ruk jaata hai!",
                "Base Case: n <= 1 -> return 1",
                "Highlight base case frame",
                [2, 3],
            ),
            (
                "code",
                "Ab stack unwind hota hai: 1 times 2 equals 2, times 3 equals 6, times 4 equals 24!",
                "Unwind: 1 -> 2 -> 6 -> 24",
                "Animate stack frames popping with return values",
                [4],
            ),
            (
                "complexity",
                "n calls ke liye Time O(n) aur call stack ke liye Space O(n). Follow karo aur recursion master karo!",
                "Time: O(n) | Space: O(n)",
                "Complexity badges + CTA",
                [],
            ),
        ]
    elif spec.topic_id == "linked_list":
        blueprints = [
            (
                "hook",
                "Linked List reverse karna har interview ka favourite hai! Sirf 3 pointers ka game hai.",
                "Reverse Linked List O(n)",
                "Show nodes 1 -> 2 -> 3 -> 4",
                [1],
            ),
            (
                "problem",
                "Hume 1, 2, 3, 4 ki links ulta karke 4, 3, 2, 1 banana hai bina extra array banaye.",
                "1->2->3->4  =>  4->3->2->1",
                "Show prev=None, curr=1, nxt=2",
                [8],
            ),
            (
                "intuition",
                "Pehle nxt equal curr.next save karo, phir curr.next ko prev ki taraf point karo. Phir prev aur curr ko aage badhao.",
                "curr.next = prev",
                "Animate arrow flipping node by node",
                [10, 11, 12, 13],
            ),
            (
                "code",
                "Jab curr None ho jaaye, toh prev humara naya head ban jaata hai!",
                "New Head = prev (4)",
                "Highlight reversed list 4 -> 3 -> 2 -> 1",
                [9, 13],
            ),
            (
                "complexity",
                "Single pass mein Time O(n) aur in-place Space O(1). Save karo revision ke liye!",
                "Time: O(n) | Space: O(1)",
                "Complexity badges + CTA",
                [],
            ),
        ]
    else:  # stack_queue
        blueprints = [
            (
                "hook",
                "Valid Parentheses solve karna hai? Stack ka LIFO rule isko super easy bana deta hai!",
                "Valid Parentheses (Stack)",
                'Show string "({[]})" and Stack',
                [1],
            ),
            (
                "problem",
                "Har opening bracket ko sahi order mein close hona chahiye. Last opened bracket sabse pehle close hoga.",
                "LIFO: Last In, First Out",
                "Show opening brackets pushing to stack",
                [2, 5],
            ),
            (
                "intuition",
                "Opening bracket mile toh stack mein push karo. Closing bracket mile toh stack pop karke match check karo.",
                "Push opening, Pop & Match closing",
                "Animate push (, {, [ then pop ], }, )",
                [6, 7, 8],
            ),
            (
                "code",
                "Agar end mein stack empty ho, toh brackets valid hain aur return True!",
                "Stack Empty => True!",
                "Highlight len(stack) == 0",
                [9],
            ),
            (
                "complexity",
                "Ek pass mein Time O(n) aur Stack ke liye Space O(n). Follow karo daily DSA visuals ke liye!",
                "Time: O(n) | Space: O(n)",
                "Complexity badges + CTA",
                [],
            ),
        ]

    scenes = []
    # For short 20-32s test Reels, condense into 4 punchy scenes (hook, problem+intuition, code, complexity)
    if d <= 32.0 and len(blueprints) == 5:
        blueprints = [
            blueprints[0],
            blueprints[2],
            blueprints[3],
            blueprints[4],
        ]
        durs = [round(max(3.0, d * w), 1) for w in (0.18, 0.34, 0.28, 0.20)]

    for idx, (stage, narr, screen_txt, hint, hl) in enumerate(blueprints, start=1):
        scenes.append(
            {
                "id": f"scene_{idx}",
                "duration_sec": durs[idx - 1],
                "visual_stage": stage,
                "narration": narr,
                "narration_tts": "",
                "on_screen_text": screen_txt,
                "visual_hint": hint,
                "highlight_lines": hl,
            }
        )
    return scenes


def build_fallback_script(parsed: ParsedPrompt) -> dict[str, Any]:
    """Deterministic grounded fallback script used when --no-llm is passed or for testing."""
    spec = get_spec(parsed.topic_id)
    scenes = _build_default_scenes(parsed, spec)
    return {
        "topic_id": spec.topic_id,
        "template_family": spec.template_family,
        "title": spec.title,
        "hook": scenes[0]["narration"],
        "learning_objective": f"Learn {spec.title} step-by-step in simple Hinglish with {spec.expected_time} time.",
        "scenes": scenes,
        "code_example": spec.reference_code,
        "algorithm_steps": spec.algorithm_steps,
        "complexity": {"time": spec.expected_time, "space": spec.expected_space},
        "cta": "Save this Reel for your next coding interview & follow for daily DSA!",
        "instagram_caption": (
            f"{spec.title} samjho sirf {parsed.target_duration_sec} seconds mein!\n\n"
            f"Input: {spec.sample_input_display}\n"
            f"Output: {spec.sample_output_display}\n"
            f"Time Complexity: {spec.expected_time} | Space Complexity: {spec.expected_space}\n\n"
            "Save karo revision ke liye aur comment karo next DSA topic!\n\n"
            "#DSA #CodingInterview #Python #HinglishCoding #Algorithms #PlacementPrep"
        ),
        "sample_input": spec.sample_input_display,
        "sample_output": spec.sample_output_display,
    }


def _extract_json_object(raw: str) -> dict[str, Any]:
    """Extract and parse the first valid JSON object from model output."""
    text = raw.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(text[start : end + 1])
        raise


def generate_script(
    parsed: ParsedPrompt,
    use_llm: bool = True,
    n_threads: int = 4,
    auto_download: bool = True,
) -> dict[str, Any]:
    """Generate a structured Hinglish DSA Reel script using Qwen2.5-1.5B-Instruct GGUF."""
    spec = get_spec(parsed.topic_id)
    baseline = build_fallback_script(parsed)

    if not use_llm:
        return baseline

    from llama_cpp import Llama

    model_path = get_qwen_model_path(auto_download=auto_download)
    llm = Llama(
        model_path=str(model_path),
        n_ctx=3072,
        n_threads=n_threads,
        verbose=False,
    )

    try:
        lang_instruction = (
            "Write natural, conversational Hinglish (everyday Hindi + English DSA terms like array, HashMap, index, target, loop, O(n)). "
            "Every scene MUST teach a DIFFERENT step — NEVER repeat the same sentence across scenes."
            if parsed.language_style != "english"
            else "Write crisp, energetic beginner-friendly English. Every scene MUST cover a different step."
        )

        scene_beats = "\n".join(
            f"- Scene {i+1} (stage={sc['visual_stage']}, {sc['duration_sec']}s): {sc['visual_hint']} | draft: {sc['narration']}"
            for i, sc in enumerate(baseline["scenes"])
        )

        system_prompt = (
            "You are an engaging Indian DSA educator creating a vertical coding Reel script. "
            "Output ONLY compact valid JSON. Each scene must have UNIQUE narration matching its stage, "
            "a short 2-5 word on_screen_text, and accurate complexity."
        )

        user_prompt = (
            f"Prompt: {parsed.raw_prompt}\n"
            f"Topic: {spec.title}\n"
            f"Input: {spec.sample_input_display} -> Output: {spec.sample_output_display}\n"
            f"Complexity: Time {spec.expected_time}, Space {spec.expected_space}\n"
            f"{lang_instruction}\n\n"
            f"Scene beats to write unique narration for ({len(baseline['scenes'])} scenes):\n{scene_beats}\n\n"
            f"Verified code:\n{spec.reference_code}\n\n"
            "Return JSON with keys:\n"
            "- title (string)\n"
            "- hook (string)\n"
            "- learning_objective (string)\n"
            f"- scenes (list of {len(baseline['scenes'])} objects: {{id, visual_stage, duration_sec, narration, on_screen_text}})\n"
            "- complexity ({time, space})\n"
            "- cta (string)\n"
            "- instagram_caption (under 35 words with hashtags)"
        )

        llm_json: dict[str, Any] | None = None
        last_err: Exception | None = None
        for attempt_temp in (0.35, 0.15):
            response = llm.create_chat_completion(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                max_tokens=1100,
                temperature=attempt_temp,
                response_format={"type": "json_object"},
            )
            raw_content = response["choices"][0]["message"]["content"]
            try:
                cand = _extract_json_object(raw_content)
                scenes_cand = cand.get("scenes", [])
                narrs = [" ".join(str(s.get("narration", "")).lower().split()) for s in scenes_cand if isinstance(s, dict)]
                if len(narrs) >= 3 and len(set(narrs)) == len(narrs):
                    llm_json = cand
                    break
                last_err = ValueError("LLM repeated scene narrations")
            except json.JSONDecodeError as exc:
                last_err = exc
        if llm_json is None:
            raise RuntimeError(f"Qwen2.5 failed to emit valid diverse JSON after retry: {last_err}")
    finally:
        # Release model RAM immediately before loading TTS/visual engines
        del llm

    # Merge LLM creative fields with deterministic template/grounding keys
    # Note: we preserve LLM's code_example and complexity so validate_script catches any hallucination!
    merged = dict(baseline)
    for k in ("title", "hook", "learning_objective", "cta", "instagram_caption"):
        if isinstance(llm_json.get(k), str) and len(llm_json[k].strip()) >= 4:
            merged[k] = llm_json[k].strip()

    if isinstance(llm_json.get("algorithm_steps"), list) and len(llm_json["algorithm_steps"]) >= 2:
        merged["algorithm_steps"] = [str(x).strip() for x in llm_json["algorithm_steps"] if str(x).strip()]

    if isinstance(llm_json.get("code_example"), str) and f"def {spec.function_name}" in llm_json["code_example"]:
        merged["code_example"] = llm_json["code_example"].strip()

    if isinstance(llm_json.get("complexity"), dict):
        comp = llm_json["complexity"]
        if comp.get("time") and comp.get("space"):
            t_m = re.search(r"O\([^)]+\)", str(comp["time"]), re.IGNORECASE)
            s_m = re.search(r"O\([^)]+\)", str(comp["space"]), re.IGNORECASE)
            merged["complexity"] = {
                "time": t_m.group(0) if t_m else str(comp["time"]),
                "space": s_m.group(0) if s_m else str(comp["space"]),
            }

    raw_scenes = llm_json.get("scenes")
    if isinstance(raw_scenes, list) and 3 <= len(raw_scenes) <= 8:
        stages = ["hook", "problem", "intuition", "code", "complexity"]
        cleaned_scenes = []
        for idx, sc in enumerate(raw_scenes):
            if not isinstance(sc, dict):
                continue
            narr = str(sc.get("narration", "")).strip()
            if len(narr.split()) < 4:
                continue
            dur = sc.get("duration_sec", parsed.target_duration_sec / len(raw_scenes))
            try:
                dur_f = max(2.5, min(18.0, float(dur)))
            except (TypeError, ValueError):
                dur_f = round(parsed.target_duration_sec / len(raw_scenes), 1)
            stage = str(sc.get("visual_stage") or stages[min(idx, len(stages) - 1)]).lower()
            if stage not in {"hook", "problem", "intuition", "code", "complexity", "step"}:
                stage = stages[min(idx, len(stages) - 1)]
            base_scene = baseline["scenes"][min(idx, len(baseline["scenes"]) - 1)]
            raw_on_screen = str(sc.get("on_screen_text") or "").strip()
            if not raw_on_screen or len(raw_on_screen) > 32 or len(raw_on_screen.split()) > 6:
                on_screen = base_scene["on_screen_text"]
            else:
                on_screen = raw_on_screen
            cleaned_scenes.append(
                {
                    "id": str(sc.get("id") or f"scene_{idx + 1}"),
                    "duration_sec": dur_f,
                    "visual_stage": stage,
                    "narration": narr,
                    "narration_tts": "",
                    "on_screen_text": on_screen,
                    "visual_hint": str(sc.get("visual_hint", "")),
                    "highlight_lines": base_scene["highlight_lines"],
                }
            )
        if len(cleaned_scenes) >= 3:
            merged["scenes"] = cleaned_scenes

    return merged
