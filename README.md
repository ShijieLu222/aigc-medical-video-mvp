# AIGC 医疗视频 MVP

将医疗长图文素材，通过 **图像 / 视频 / 语音** 三类 AI 能力，生成带微动画、配音、字幕、文字气泡的科普视频。

> 当前阶段：**框架 + 工作流骨架**。AI 默认走 `mock` 适配器，便于本地跑通流程后再接真实 API。

## 快速开始

```bash
# 1. 后端
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env
uvicorn app.main:app --reload --port 8000

# 2. 前端（后续 Sprint 接入）
cd frontend
npm install
npm run dev
```

API 文档：http://localhost:8000/docs

## 目录结构

```
aigc-medical-video-mvp/
├── docs/                 # 流程、API 选型、MVP 路线图
├── backend/              # Python FastAPI 编排层
│   └── app/
│       ├── api/          # HTTP 路由
│       ├── models/       # 结构化数据（模型间交接格式）
│       ├── services/
│       │   ├── workflow/ # 20 步状态机
│       │   └── adapters/ # 图像/视频/语音 API 适配器
│       └── storage/      # 任务与中间产物
└── frontend/             # React 工作台（MVP 逐步补齐）
```

## MVP 范围

| Sprint | 目标 |
|--------|------|
| **S0（当前）** | 项目骨架、工作流状态机、Mock AI、REST API |
| **S1** | 素材上传 + OCR + 分镜列表 + 审核 API |
| **S2** | 组件生成 + 简单画布排版前端 |
| **S3** | 视频/语音 Mock → 真实 API 替换 |
| **S4** | 气泡排版 + 导出 |

详见 [docs/MVP_ROADMAP.md](docs/MVP_ROADMAP.md)

## AI API 策略

**是的，通常需要多个 API（或同一云厂商的多条产品线）**，因为：

- 图像模型：理解长图、OCR、生成 PNG 贴图
- 视频模型：图生微动画、分镜片段合成
- 语音模型：TTS 配音、ASR 时间戳

本项目用 **适配器模式** 统一接口，MVP 先用 `mock`，再逐个替换为真实供应商。

详见 [docs/AI_API_GUIDE.md](docs/AI_API_GUIDE.md)

## License

MIT
