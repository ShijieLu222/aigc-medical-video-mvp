from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import settings
from app.models.schemas import (
    ApproveStepRequest,
    CreateTaskRequest,
    TaskStatus,
    USER_GATE_STEPS,
    WorkflowStep,
)
from app.services.adapters.mock import (
    get_image_adapter,
    get_video_adapter,
    get_voice_adapter,
)


class TaskStore:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def _task_dir(self, task_id: str) -> Path:
        d = self.root / task_id
        d.mkdir(parents=True, exist_ok=True)
        return d

    def save_meta(self, task_id: str, data: dict[str, Any]) -> None:
        path = self._task_dir(task_id) / "meta.json"
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def load_meta(self, task_id: str) -> dict[str, Any]:
        path = self._task_dir(task_id) / "meta.json"
        if not path.exists():
            raise KeyError(task_id)
        return json.loads(path.read_text(encoding="utf-8"))

    def save_artifact(self, task_id: str, name: str, payload: Any) -> None:
        path = self._task_dir(task_id) / f"{name}.json"
        if hasattr(payload, "model_dump"):
            data = payload.model_dump()
        else:
            data = payload
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


class WorkflowEngine:
    AUTO_STEPS = [
        WorkflowStep.CONTENT_UNDERSTAND,
        WorkflowStep.OCR,
        WorkflowStep.STICKER_PROMPT,
        WorkflowStep.STORYBOARD_SCRIPT,
        WorkflowStep.DYNAMIC_PROMPT,
        WorkflowStep.STICKER_GENERATE,
        WorkflowStep.STORYBOARD_VISUAL,
        WorkflowStep.MICRO_ANIMATION,
        WorkflowStep.STORYBOARD_VIDEO,
        WorkflowStep.AUDIO_TIMESTAMP,
        WorkflowStep.TTS_REGEN,
        WorkflowStep.VOICE_SYNC,
        WorkflowStep.FINAL_COMPOSE,
    ]

    def __init__(self) -> None:
        self.store = TaskStore(Path(settings.STORAGE_ROOT))

    def create_task(self, req: CreateTaskRequest) -> TaskStatus:
        task_id = str(uuid.uuid4())[:8]
        meta = {
            "task_id": task_id,
            "title": req.title,
            "aspect_ratio": req.aspect_ratio.value,
            "style_preset": req.style_preset,
            "target_duration_sec": req.target_duration_sec,
            "current_step": WorkflowStep.UPLOAD.value,
            "status": "waiting_user",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "artifacts": {},
        }
        self.store.save_meta(task_id, meta)
        return self._to_status(meta)

    def get_status(self, task_id: str) -> TaskStatus:
        return self._to_status(self.store.load_meta(task_id))

    async def upload_material(self, task_id: str, filename: str) -> TaskStatus:
        meta = self.store.load_meta(task_id)
        meta["upload_filename"] = filename
        meta["status"] = "running"
        self.store.save_meta(task_id, meta)
        await self._run_auto_pipeline(task_id)
        return self.get_status(task_id)

    async def approve_step(
        self, task_id: str, req: ApproveStepRequest
    ) -> TaskStatus:
        meta = self.store.load_meta(task_id)
        step = WorkflowStep(meta["current_step"])

        if req.regenerate_targets:
            meta["regenerate_targets"] = req.regenerate_targets
            meta["status"] = "running"
            self.store.save_meta(task_id, meta)
            await self._run_auto_pipeline(task_id, from_step=step)
            return self.get_status(task_id)

        if req.layout is not None:
            self.store.save_artifact(task_id, "layout", [l.model_dump() for l in req.layout])

        if not req.approved:
            meta["status"] = "waiting_user"
            meta["message"] = req.comment or "等待用户修改"
            self.store.save_meta(task_id, meta)
            return self._to_status(meta)

        next_step = self._next_step(step)
        meta["current_step"] = next_step.value
        meta["message"] = ""
        if next_step in USER_GATE_STEPS and next_step != WorkflowStep.EXPORT:
            meta["status"] = "waiting_user"
        elif next_step == WorkflowStep.EXPORT:
            meta["status"] = "completed"
            meta["progress_pct"] = 100
        else:
            meta["status"] = "running"
        self.store.save_meta(task_id, meta)

        if meta["status"] == "running":
            await self._run_auto_pipeline(task_id)
        return self.get_status(task_id)

    async def _run_auto_pipeline(
        self, task_id: str, from_step: WorkflowStep | None = None
    ) -> None:
        meta = self.store.load_meta(task_id)
        image = get_image_adapter()
        video = get_video_adapter()
        voice = get_voice_adapter()
        image_path = meta.get("upload_filename", "sample.png")

        content = await image.understand_content(image_path)
        self.store.save_artifact(task_id, "content_map", content)
        meta["artifacts"]["content_map"] = content.model_dump()

        ocr = await image.ocr(image_path)
        self.store.save_artifact(task_id, "ocr", ocr)
        meta["artifacts"]["ocr"] = ocr.model_dump()

        prompts = await image.generate_sticker_prompts(content, ocr)
        meta["artifacts"]["sticker_prompts"] = prompts

        storyboards = await image.generate_storyboards(content, ocr)
        storyboards = await image.generate_dynamic_prompts(storyboards)
        self.store.save_artifact(task_id, "storyboards", storyboards)
        meta["artifacts"]["storyboards"] = storyboards.model_dump()

        components = await image.generate_stickers(prompts)
        self.store.save_artifact(task_id, "components", components)
        meta["artifacts"]["components"] = components.model_dump()

        clip_paths = []
        for sb in storyboards.items:
            clip = await video.generate_micro_animation(
                sb.id, "layout.json", sb.dynamic_prompt
            )
            clip_paths.append(clip)
        meta["artifacts"]["video_clips"] = clip_paths

        narration = " ".join(sb.narration for sb in storyboards.items)
        durations = [sb.duration_ms for sb in storyboards.items]
        audio_path, timestamps = await voice.synthesize(narration, durations)
        self.store.save_artifact(task_id, "timestamps", timestamps)
        meta["artifacts"]["audio_path"] = audio_path
        meta["artifacts"]["timestamps"] = timestamps.model_dump()

        final_path = await video.compose_final(clip_paths, audio_path, timestamps)
        meta["artifacts"]["final_video"] = final_path

        meta["current_step"] = WorkflowStep.REVIEW_COMPONENTS.value
        meta["status"] = "waiting_user"
        meta["progress_pct"] = 45
        meta["message"] = "自动流程已完成至组件审核，请在前端审核"
        self.store.save_meta(task_id, meta)

    def _next_step(self, step: WorkflowStep) -> WorkflowStep:
        order = list(WorkflowStep)
        idx = order.index(step)
        if idx + 1 >= len(order):
            return WorkflowStep.EXPORT
        return order[idx + 1]

    def _to_status(self, meta: dict[str, Any]) -> TaskStatus:
        return TaskStatus(
            task_id=meta["task_id"],
            title=meta["title"],
            current_step=WorkflowStep(meta["current_step"]),
            status=meta["status"],
            progress_pct=meta.get("progress_pct", 0),
            message=meta.get("message", ""),
            artifacts=meta.get("artifacts", {}),
        )


workflow_engine = WorkflowEngine()
