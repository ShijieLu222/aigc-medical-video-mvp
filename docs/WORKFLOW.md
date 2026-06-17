# 20 步工作流（与 PDF 对齐）

## 五阶段总览

```mermaid
flowchart TB
    subgraph P1 [阶段一 素材输入与内容理解]
        S1[1 用户上传] --> S2[2 图文理解]
        S2 --> S3[3 OCR识别]
    end

    subgraph P2 [阶段二 Prompt与图像组件化]
        S3 --> S4[4 贴图Prompt]
        S3 --> S5[5 分镜脚本]
        S5 --> S6[6 动态Prompt]
        S4 --> S7[7 生成贴图组件]
        S7 --> S8[8 分镜视觉资产]
        S8 --> S9[9 用户审核组件]
        S5 --> S10[10 用户审核分镜]
    end

    subgraph P3 [阶段三 审核与排版]
        S9 --> S11[11 用户画布排版]
        S10 --> S11
    end

    subgraph P4 [阶段四 微动画与语音]
        S11 --> S12[12 微动画生成]
        S12 --> S13[13 分镜视频输出]
        S13 --> S14[14 用户审核动画]
        S13 --> S15[15 音频时间戳]
        S15 --> S16[16 高质量配音]
        S16 --> S17[17 语音同步数据]
    end

    subgraph P5 [阶段五 气泡与成片]
        S17 --> S18[18 用户气泡排版]
        S18 --> S19[19 最终合成]
        S19 --> S20[20 成片导出]
    end
```

## 用户介入节点（7 个）

| 节点 | 步骤 | MVP 前端页面 |
|------|------|-------------|
| 素材上传 | 1 | `/upload` |
| 组件审核 | 9 | `/review/components` |
| 分镜审核 | 10 | `/review/storyboard` |
| 画布排版 | 11 | `/editor/layout` |
| 动画审核 | 14 | `/review/animation` |
| 气泡排版 | 18 | `/editor/bubbles` |
| 最终导出 | 20 | `/export` |

中间步骤（2–8, 12–13, 15–17, 19）由后端自动执行，**不弹确认框**。

## 结构化交接数据（模型间 JSON）

| 数据对象 | 生产者 | 消费者 |
|----------|--------|--------|
| ContentMap | 图像 | 分镜/语音 |
| OCRTextList | 图像/OCR | 语音 |
| StoryboardList | 图像 | 视频/用户 |
| ComponentLibrary | 图像 | 用户/视频 |
| StoryboardLayout | **用户** | 视频 |
| TimestampList | 语音 | 视频/用户 |

定义见 `backend/app/models/schemas.py`。

## 局部重生成

审核页提交 `regenerate_targets: ["component:organ_01"]` 时，工作流只重跑依赖该资源的步骤，已 `approved` 的步骤读缓存。
