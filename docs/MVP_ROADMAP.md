# MVP 开发路线图

## 你要先定什么框架？

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────────────┐
│  Web 前端    │────▶│  Python 编排后端   │────▶│  AI 适配器（多个）    │
│  React      │     │  FastAPI + 状态机  │     │  图像 / 视频 / 语音   │
└─────────────┘     └──────────────────┘     └─────────────────────┘
                              │
                              ▼
                     ┌──────────────────┐
                     │  本地/对象存储     │
                     │  中间产物 + 版本   │
                     └──────────────────┘
```

**Coding 语言建议：**
- **后端编排：Python**（FastAPI）— 调 AI API、跑工作流、存 JSON 最顺手
- **前端：TypeScript + React** — 画布编辑器、视频预览
- **视频合成辅助：FFmpeg**（Python 子进程调用）— 最终成片拼接

---

## Sprint 0（当前）：定框架 ✅

- [x] Git 仓库 + 目录结构
- [x] 工作流 20 步枚举 + 状态机骨架
- [x] 结构化数据模型（ContentMap / Storyboard / Component…）
- [x] Image / Video / Voice 三个 Mock 适配器
- [x] REST API：创建任务、查进度、触发审核节点

**验收：** `curl` 能创建任务并跑完 Mock 全流程。

---

## Sprint 1：素材 → 理解 → 分镜

**用户可见：** 上传页 + 分镜列表页

| 步骤 | 做什么 | 调哪个 API |
|------|--------|-----------|
| 1 | 上传长图文 | 无 AI，纯文件存储 |
| 2 | 图文内容理解 | 图像大模型（Vision） |
| 3 | OCR 文字识别 | OCR 或 Vision+OCR |
| 5 | 生成分镜脚本 | 图像/文本大模型 |
| 10 | 用户审核分镜 | 前端 + 后端存版本 |

**Coding 操作示例：**
```python
# 1. 读上传的图片
# 2. 调 image_adapter.understand_content(image_path) → ContentMap
# 3. 调 image_adapter.ocr(image_path) → OCRTextList
# 4. 调 image_adapter.generate_storyboards(content_map, ocr) → StoryboardList
# 5. 保存 JSON 到 storage/tasks/{task_id}/
```

---

## Sprint 2：组件 + 画布排版

| 步骤 | 做什么 |
|------|--------|
| 4,7 | 贴图 Prompt → 生成 PNG 组件库 |
| 8 | 分镜视觉资产包 |
| 9 | 用户审核组件（单组件重生成） |
| 11 | **画布拖拽排版** → 输出 StoryboardLayout JSON |

**前端重点：** Fabric.js / Konva 画布，输出 `{x, y, scale, rotation, layer}`。

---

## Sprint 3：动画 + 语音

| 步骤 | 做什么 | API |
|------|--------|-----|
| 6 | 动态 Prompt | 图像模型 |
| 12-13 | 微动画 + 分镜视频 | **视频大模型** |
| 14 | 用户审动画 | 视频播放器 + 逐帧 |
| 15-17 | TTS + 时间戳 | **语音大模型** |

---

## Sprint 4：气泡 + 导出

| 步骤 | 做什么 |
|------|--------|
| 18 | 气泡/字幕排版（画布 + 时间轴） |
| 19-20 | FFmpeg 合成 + 下载 MP4 |

---

## 每个 AI 名词 → 实际 Coding 在干什么

| 名词 | 含义 | Python 里大致怎么做 |
|------|------|---------------------|
| **OCR** | 从长图里抠出标题、正文、数字、医学术语 | `PaddleOCR` 本地跑，或调云 Vision API；输出结构化 JSON |
| **Prompt 生成** | 把内容图「翻译」成给 AI 的指令 | `llm.chat(system=模板, user=content_map)` → 字符串列表 |
| **贴图生成** | 按 Prompt 出透明 PNG（人物/器官/图标） | `image_gen_api(prompt, transparent=True)` → 存 PNG |
| **微动画** | 让静态分层图「微动」（点头、呼吸、平移） | 调 **图生视频 API**，输入：分层图 + dynamic_prompt |
| **TTS** | 文字转配音 | 调语音 API，`text → wav/mp3` |
| **时间戳** | 每句字幕/气泡何时出现（毫秒） | TTS 返回 word-level timing，或 ASR 对齐；输出 timeline JSON |
| **局部重生成** | 只重做某一个组件/分镜 | 工作流只重跑该 step，其他 step 读已缓存产物 |

---

## 是否要用多个 AI API？

**建议：MVP 阶段 3 个适配器，可以来自 1～3 家供应商。**

| 方案 | 说明 |
|------|------|
| **A. 一家全家桶** | 如阿里云（通义视觉+视频+语音）、火山引擎 — 账号统一，但各能力模型 ID 不同 |
| **B. 组合最优** | OCR 用 PaddleOCR 本地免费；贴图用 Midjourney/SD API；视频用 Kling/Runway；TTS 用 Azure/Minimax |
| **C. MVP Mock** | 全部 mock，先跑通 UI 和工作流，再逐个替换 |

代码里已预留：
- `IMAGE_PROVIDER=mock|openai|dashscope|...`
- `VIDEO_PROVIDER=mock|...`
- `VOICE_PROVIDER=mock|...`

**替换时只改适配器实现，不动工作流。**
