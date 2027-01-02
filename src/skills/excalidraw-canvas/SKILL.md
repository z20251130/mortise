---
name: excalidraw-canvas
description: 何时使用：要在一张可共同涂改的图上讨论流程、架构、方案对比或结构布局时
---

# Excalidraw 共同画图

## 协作回路

写标准 `.excalidraw`（JSON v2）→ 对方在画布直接编辑并保存 → 读回同一文件识别改动（元素 `text`、新增元素、`isDeleted`）。编辑器的打开与自检见 `references/editor.md`；当前场景未提供该文件时，直接交付 `.excalidraw` 文件路径。

## 落点

随需求留档的画布落需求夹 `assets/<主题>.excalidraw`（目录不存在先建；已有同名文件视为续改；`assets/` 不可写时报错停下，不退回写仓根）。临时生成脚本与自检截图按章程落需求夹 `tmp/`，用完即弃。

## Excalidraw 0.18 格式铁律

- 顶层骨架：`type: "excalidraw"`、`version: 2`、`source`、`elements`、`appState`（含 `gridSize: null`、`viewBackgroundColor`、`currentItemFontFamily`）、`files`。
- 元素 `type` 只用 `rectangle` / `ellipse` / `text` / `arrow` / `line` / `freedraw` / `frame`；禁用 `rect`（写了会静默消失且无报错）。
- 圆角 `roundness`：直角取 `null`，`rectangle` 圆角取 `{"type": 3}`，`arrow` 圆角取 `{"type": 2}`；多点 `points` 相对起点 `(x, y)`，可为负。
- 箭头与图形双向绑定须同时写两端：箭头侧 `startBinding` / `endBinding`（含 `elementId`、`focus`、`gap`），图形侧 `boundElements` 追加 `{"id": 箭头id, "type": "arrow"}`；用原语库时 `arrow(..., start_box=..., end_box=...)` 与 `bind(box, ar)` 两步均须调用。
- 文本用自由文本（`containerId: null`）+ 相同 `groupIds` 与图形成组，不做容器绑定（防字宽估算偏差裁字）。
- 字体 `fontFamily: 5`（手写中文回退）、`2`（无衬线）；全角字宽约等于 `fontSize`，行高 `1.25`。

## 原语库

原语库在 `<本技能目录>/scripts/lib.py`：`rect` / `ellipse` / `text` / `arrow` / `bind` / `scene` 负责生成元素、双向绑定与 v2 骨架。

## 读回失败

目标 `.excalidraw` 非合法 JSON 或缺 `elements` 列表时，停止并把路径与错误转告对方，不覆写损坏文件。
