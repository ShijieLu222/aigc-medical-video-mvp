# AI API 选型与接入指南

## 三类能力，为什么通常要分开？

PDF 要求的是 **三个大模型协同**，不是「一个 ChatGPT 全包」：

```
图像大模型 ──▶ 理解、OCR、Prompt、PNG 贴图、分镜描述
视频大模型 ──▶ 图/层 + 动态 Prompt → 微动画片段
语音大模型 ──▶ TTS 配音、时间戳、字幕对齐
```

每家厂商产品线不同，所以 coding 时用 **适配器接口** 抽象，底层可换供应商。

---

## 各能力常见选项（2025 参考）

### 图像（理解 + OCR + 生图）

| 能力 | 可选方案 | 备注 |
|------|----------|------|
| 图文理解 | GPT-4o Vision、通义 VL、GLM-4V | 输出 ContentMap JSON |
| OCR | PaddleOCR（本地）、Azure Read、通义 OCR | 医疗场景要求数字/单位不改写 |
| 贴图生图 | DALL·E 3、SD API、通义万相、即梦 | 需透明 PNG 可能要后处理 |

### 视频（微动画）

| 方案 | 特点 |
|------|------|
| 可灵 Kling API | 图生视频，适合微动效 |
| Runway Gen-3 | 质量高，偏贵 |
| 火山/阿里视频生成 | 国内接入方便 |
| **MVP 降级** | FFmpeg 对静态图做 Ken Burns 缩放平移，先假动画 |

### 语音（TTS + 时间戳）

| 方案 | 特点 |
|------|------|
| Azure Speech | 词级时间戳成熟 |
| 阿里/火山 TTS | 中文医疗发音库可自建 |
| OpenAI TTS | 简单，时间戳需另做对齐 |
| **MVP 降级** | edge-tts 免费 + 估算时间戳 |

---

## Python 接入模式（统一写法）

```python
# backend/app/services/adapters/base.py 定义接口
class ImageAdapter(Protocol):
    async def understand_content(self, image_path: str) -> ContentMap: ...
    async def ocr(self, image_path: str) -> OCRTextList: ...
    async def generate_sticker(self, prompt: str) -> str: ...  # 返回 PNG 路径

# 具体实现
class DashScopeImageAdapter(ImageAdapter):
    async def ocr(self, image_path: str) -> OCRTextList:
        # httpx.post("https://dashscope.aliyuncs.com/...", ...)
        ...

# 工厂按 .env 选择
def get_image_adapter() -> ImageAdapter:
    if settings.IMAGE_PROVIDER == "mock":
        return MockImageAdapter()
    if settings.IMAGE_PROVIDER == "dashscope":
        return DashScopeImageAdapter(...)
```

**工作流只调用 `get_image_adapter()`，不关心底层是哪家。**

---

## MVP 推荐接入顺序

1. **Mock 全流程** — 验证状态机、API、存储（当前）
2. **真实 OCR** — PaddleOCR 本地，零成本、医疗数字准确
3. **真实 Vision** — 一个多模态模型做 ContentMap + 分镜
4. **真实 TTS** — 先出声音，时间戳可估算
5. **真实视频** — 最后接，成本最高；之前可用 FFmpeg 占位

---

## 环境变量

复制 `.env.example` → `.env`，按供应商填 Key：

```bash
IMAGE_PROVIDER=mock      # 开发阶段
VIDEO_PROVIDER=mock
VOICE_PROVIDER=mock
```

切换到真实 API 时只改 provider 和 key，无需改业务代码。
