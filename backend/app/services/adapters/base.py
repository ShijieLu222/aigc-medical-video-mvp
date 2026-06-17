from __future__ import annotations

from typing import Protocol

from app.models.schemas import (
    ComponentLibrary,
    ContentMap,
    OCRTextList,
    StoryboardList,
    TimestampList,
)


class ImageAdapter(Protocol):
    """图像大模型：理解 / OCR / Prompt / 贴图 / 分镜"""

    async def understand_content(self, image_path: str) -> ContentMap: ...

    async def ocr(self, image_path: str) -> OCRTextList: ...

    async def generate_sticker_prompts(
        self, content: ContentMap, ocr: OCRTextList
    ) -> list[str]: ...

    async def generate_storyboards(
        self, content: ContentMap, ocr: OCRTextList
    ) -> StoryboardList: ...

    async def generate_dynamic_prompts(
        self, storyboards: StoryboardList
    ) -> StoryboardList: ...

    async def generate_stickers(self, prompts: list[str]) -> ComponentLibrary: ...


class VideoAdapter(Protocol):
    """视频大模型：微动画 / 分镜视频 / 合成"""

    async def generate_micro_animation(
        self,
        storyboard_id: str,
        layout_path: str,
        dynamic_prompt: str,
    ) -> str: ...

    async def compose_final(
        self,
        video_clips: list[str],
        audio_path: str,
        timestamps: TimestampList,
    ) -> str: ...


class VoiceAdapter(Protocol):
    """语音大模型：TTS / 时间戳"""

    async def synthesize(
        self, text: str, storyboard_durations_ms: list[int]
    ) -> tuple[str, TimestampList]: ...

    async def extract_timestamps(self, audio_path: str) -> TimestampList: ...
