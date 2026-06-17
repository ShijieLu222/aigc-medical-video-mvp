"""Structured data passed between AI models and the workflow."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class AspectRatio(str, Enum):
    PORTRAIT = "9:16"
    LANDSCAPE = "16:9"
    SQUARE = "1:1"


class WorkflowStep(str, Enum):
    """20 steps aligned with the product PDF."""

    UPLOAD = "step_01_upload"
    CONTENT_UNDERSTAND = "step_02_content_understand"
    OCR = "step_03_ocr"
    STICKER_PROMPT = "step_04_sticker_prompt"
    STORYBOARD_SCRIPT = "step_05_storyboard_script"
    DYNAMIC_PROMPT = "step_06_dynamic_prompt"
    STICKER_GENERATE = "step_07_sticker_generate"
    STORYBOARD_VISUAL = "step_08_storyboard_visual"
    REVIEW_COMPONENTS = "step_09_review_components"
    REVIEW_STORYBOARD = "step_10_review_storyboard"
    LAYOUT = "step_11_layout"
    MICRO_ANIMATION = "step_12_micro_animation"
    STORYBOARD_VIDEO = "step_13_storyboard_video"
    REVIEW_ANIMATION = "step_14_review_animation"
    AUDIO_TIMESTAMP = "step_15_audio_timestamp"
    TTS_REGEN = "step_16_tts_regen"
    VOICE_SYNC = "step_17_voice_sync"
    BUBBLE_LAYOUT = "step_18_bubble_layout"
    FINAL_COMPOSE = "step_19_final_compose"
    EXPORT = "step_20_export"


USER_GATE_STEPS = {
    WorkflowStep.UPLOAD,
    WorkflowStep.REVIEW_COMPONENTS,
    WorkflowStep.REVIEW_STORYBOARD,
    WorkflowStep.LAYOUT,
    WorkflowStep.REVIEW_ANIMATION,
    WorkflowStep.BUBBLE_LAYOUT,
    WorkflowStep.EXPORT,
}


class CreateTaskRequest(BaseModel):
    title: str = "未命名医疗视频"
    aspect_ratio: AspectRatio = AspectRatio.PORTRAIT
    style_preset: str = "medical_flat"
    target_duration_sec: int = Field(default=60, ge=30, le=180)


class ContentMap(BaseModel):
    theme: str
    chapters: list[dict[str, Any]] = Field(default_factory=list)
    visual_elements: list[str] = Field(default_factory=list)
    narrative_logic: str = ""


class OCRTextItem(BaseModel):
    text: str
    category: str
    bbox: list[float] | None = None


class OCRTextList(BaseModel):
    items: list[OCRTextItem] = Field(default_factory=list)
    raw_text: str = ""


class StoryboardItem(BaseModel):
    id: str
    order: int
    theme: str
    visual_description: str
    dialogue: str
    narration: str
    duration_ms: int
    dynamic_prompt: str = ""


class StoryboardList(BaseModel):
    items: list[StoryboardItem] = Field(default_factory=list)


class ComponentItem(BaseModel):
    id: str
    type: str
    prompt: str
    file_path: str | None = None
    style_params: dict[str, Any] = Field(default_factory=dict)


class ComponentLibrary(BaseModel):
    items: list[ComponentItem] = Field(default_factory=list)


class LayoutElement(BaseModel):
    component_id: str
    x: float
    y: float
    scale: float = 1.0
    rotation: float = 0.0
    layer: int = 0


class StoryboardLayout(BaseModel):
    storyboard_id: str
    elements: list[LayoutElement] = Field(default_factory=list)
    frozen: bool = False


class TimestampItem(BaseModel):
    text: str
    start_ms: int
    end_ms: int
    type: str


class TimestampList(BaseModel):
    items: list[TimestampItem] = Field(default_factory=list)


class TaskStatus(BaseModel):
    task_id: str
    title: str
    current_step: WorkflowStep
    status: str
    progress_pct: int = 0
    message: str = ""
    artifacts: dict[str, Any] = Field(default_factory=dict)


class ApproveStepRequest(BaseModel):
    approved: bool = True
    comment: str = ""
    regenerate_targets: list[str] = Field(default_factory=list)
    layout: list[StoryboardLayout] | None = None
    bubble_layout: dict[str, Any] | None = None
