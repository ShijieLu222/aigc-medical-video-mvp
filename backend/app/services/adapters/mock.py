"""Mock adapters for local MVP — replace with real API clients later."""

from __future__ import annotations

from app.models.schemas import (
    ComponentItem,
    ComponentLibrary,
    ContentMap,
    OCRTextItem,
    OCRTextList,
    StoryboardItem,
    StoryboardList,
    TimestampItem,
    TimestampList,
)
from app.services.adapters.base import ImageAdapter, VideoAdapter, VoiceAdapter


class MockImageAdapter:
    async def understand_content(self, image_path: str) -> ContentMap:
        return ContentMap(
            theme="高血压科普",
            chapters=[{"title": "概述", "summary": "血压定义与危害"}],
            visual_elements=["心脏", "血压计", "医生"],
            narrative_logic="概述 → 危害 → 预防",
        )

    async def ocr(self, image_path: str) -> OCRTextList:
        return OCRTextList(
            items=[
                OCRTextItem(text="高血压", category="title"),
                OCRTextItem(text="收缩压≥140mmHg", category="medical_term"),
                OCRTextItem(text="140", category="number"),
            ],
            raw_text="高血压 收缩压≥140mmHg",
        )

    async def generate_sticker_prompts(
        self, content: ContentMap, ocr: OCRTextList
    ) -> list[str]:
        return [
            "flat medical style doctor character, transparent PNG",
            "human heart organ illustration, transparent PNG",
            "blood pressure monitor icon, transparent PNG",
        ]

    async def generate_storyboards(
        self, content: ContentMap, ocr: OCRTextList
    ) -> StoryboardList:
        return StoryboardList(
            items=[
                StoryboardItem(
                    id="sb_01",
                    order=1,
                    theme="开场",
                    visual_description="医生介绍高血压",
                    dialogue="什么是高血压？",
                    narration="今天我们来了解高血压",
                    duration_ms=5000,
                ),
                StoryboardItem(
                    id="sb_02",
                    order=2,
                    theme="标准",
                    visual_description="血压计与数字标注",
                    dialogue="收缩压140毫米汞柱",
                    narration="收缩压大于等于140mmHg可诊断",
                    duration_ms=8000,
                ),
            ]
        )

    async def generate_dynamic_prompts(
        self, storyboards: StoryboardList
    ) -> StoryboardList:
        for item in storyboards.items:
            item.dynamic_prompt = f"{item.theme}: subtle nod, gentle zoom"
        return storyboards

    async def generate_stickers(self, prompts: list[str]) -> ComponentLibrary:
        types = ["person", "organ", "icon"]
        return ComponentLibrary(
            items=[
                ComponentItem(
                    id=f"comp_{i:02d}",
                    type=types[i % len(types)],
                    prompt=p,
                    file_path=f"mock/comp_{i:02d}.png",
                )
                for i, p in enumerate(prompts)
            ]
        )


class MockVideoAdapter:
    async def generate_micro_animation(
        self, storyboard_id: str, layout_path: str, dynamic_prompt: str
    ) -> str:
        return f"mock/videos/{storyboard_id}.mp4"

    async def compose_final(
        self,
        video_clips: list[str],
        audio_path: str,
        timestamps: TimestampList,
    ) -> str:
        return "mock/output/final.mp4"


class MockVoiceAdapter:
    async def synthesize(
        self, text: str, storyboard_durations_ms: list[int]
    ) -> tuple[str, TimestampList]:
        ts: list[TimestampItem] = []
        cursor = 0
        for i, dur in enumerate(storyboard_durations_ms):
            ts.append(
                TimestampItem(
                    text=f"分镜{i + 1}旁白",
                    start_ms=cursor,
                    end_ms=cursor + dur,
                    type="subtitle",
                )
            )
            cursor += dur
        return "mock/audio/final.wav", TimestampList(items=ts)

    async def extract_timestamps(self, audio_path: str) -> TimestampList:
        return TimestampList(
            items=[
                TimestampItem(text="示例", start_ms=0, end_ms=2000, type="speech")
            ]
        )


def get_image_adapter() -> ImageAdapter:
    from app.config import settings

    if settings.IMAGE_PROVIDER == "mock":
        return MockImageAdapter()
    raise NotImplementedError(
        f"Image provider '{settings.IMAGE_PROVIDER}' not implemented yet. "
        "Add adapter in app/services/adapters/"
    )


def get_video_adapter() -> VideoAdapter:
    from app.config import settings

    if settings.VIDEO_PROVIDER == "mock":
        return MockVideoAdapter()
    raise NotImplementedError(
        f"Video provider '{settings.VIDEO_PROVIDER}' not implemented yet."
    )


def get_voice_adapter() -> VoiceAdapter:
    from app.config import settings

    if settings.VOICE_PROVIDER == "mock":
        return MockVoiceAdapter()
    raise NotImplementedError(
        f"Voice provider '{settings.VOICE_PROVIDER}' not implemented yet."
    )
