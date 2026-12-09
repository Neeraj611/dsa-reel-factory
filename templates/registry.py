"""Template dispatcher mapping template_family -> scene renderer."""

from __future__ import annotations

from typing import Callable
from PIL import Image, ImageDraw

from app.validate_script import ReelScript, SceneSpec
from templates import (
    arrays,
    binary_search,
    hashmap,
    linked_list,
    recursion,
    sorting,
    stack_queue,
)
from templates.base import ThemePalette

SceneRenderer = Callable[
    [Image.Image, ImageDraw.ImageDraw, ThemePalette, SceneSpec, float, ReelScript],
    None,
]

TEMPLATE_REGISTRY: dict[str, SceneRenderer] = {
    "hashmap": hashmap.render_scene,
    "arrays": arrays.render_scene,
    "binary_search": binary_search.render_scene,
    "sorting": sorting.render_scene,
    "recursion": recursion.render_scene,
    "linked_list": linked_list.render_scene,
    "stack_queue": stack_queue.render_scene,
}


def get_template_renderer(family: str) -> SceneRenderer:
    return TEMPLATE_REGISTRY.get(family, hashmap.render_scene)
