# RemoveBG 抠图 — ComfyUI Custom Node

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

调用 [remove.bg](https://www.remove.bg/) API 进行 AI 智能抠图。输入图片，输出 color 图和 alpha 蒙版，支持阴影和输出尺寸选择。

## 功能

- AI 自动识别并移除图片背景
- 输出独立 color 图（RGB）+ alpha 蒙版
- 支持三种输出尺寸（Automatic / Preview / Full）
- 支持 AI 阴影（Off / AutoDetect / Car / 3D / Drop）
- 可保存为透明 PNG

## 安装

```bash
cd ComfyUI/custom_nodes/
git clone https://github.com/your/comfyui-removebg.git
```

重启 ComfyUI，节点出现在 `image/removebg` 分类下。

## 工作流

导入 `workfow/workflow.json` 即可获得完整工作流：

```
                        ┌→ PreviewImage (color 参考图)
                        │
[Load Image] → [RemoveBG] ─→ PreviewImage (蒙版预览)
                        │
                        └→ [保存透明 PNG] ← MASK
                              ↓
                        透明 PNG 保存到 output/
```

## 节点说明

### RemoveBG 抠图

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `image` | IMAGE | - | 输入图片 |
| `api_key` | STRING | - | remove.bg API Key |
| `size` | COMBO | `Automatic` | `Automatic`(≤25MP) / `Preview Size`(小尺寸) / `Full Size`(≤50MP，耗1积分) |
| `shadow_type` | COMBO | `Off` | `Off` / `AutoDetect` / `Car` / `3D` / `Drop` |

| 输出 | 类型 | 说明 |
|------|------|------|
| `IMAGE` | IMAGE | color 图（RGB） |
| `MASK` | MASK | alpha 蒙版 |
| `MASK_PREVIEW` | IMAGE | 蒙版灰度预览图 |

### 保存透明 PNG

| 参数 | 类型 | 说明 |
|------|------|------|
| `images` | IMAGE | color 图 |
| `masks` | MASK | alpha 蒙版 |

输出：透明 PNG，保存至 ComfyUI `output/` 目录。

## 技术细节

- 内部使用 `format=zip` 请求 API，通过 `zipfile` 在内存中解包
- color.jpg + alpha.png 合成 RGBA 透明 PNG
- 同步调用，超时 60 秒
- 无额外依赖（requests、Pillow、numpy、torch 均为 ComfyUI 内置）

## License

MIT
