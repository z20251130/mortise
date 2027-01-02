---
name: excalidraw-canvas
description: 何时使用：要与业主在一张可共同涂改的图上讨论（架构、泳道、流程、方案对比）时——把图画成 .excalidraw 文件并用 Orca 的 Excalidraw 插件打开，业主直接改、我读回
---

# 用 Excalidraw 和业主共同画图

Orca 的 Excalidraw 插件（`stablyai.orca-excalidraw`）只贡献文件编辑器，不给 Bot 任何工具——不能「调用」它，
但可以**直接写 `.excalidraw` 文件**（JSON），插件会在画布上实时显示磁盘变化；业主改完保存，我读文件。

## 流程

1. 用 `lib.py` 的原语生成 `/home/z/桌面/canvas/<主题>.excalidraw`（`gen.py` 是一份泳道图示例）。
2. 放哪先问业主（默认候选：`~/桌面/canvas/` 讨论用、需求夹 `assets/` 随需求走）。打开：`orca plugin open stablyai.orca-excalidraw --editor '<绝对路径>'`——**目录不在任何 workspace 里时，Orca 会把它登记成一个项目**（`orca repo list` 可见，无 CLI 移除）。
3. 自检：`orca plugin shot stablyai.orca-excalidraw --editor '<路径>' --width 2400 --height 2000 --out /tmp/x.png` 再看图；
   shot 的视口只显示内容中部，底部内容要另截或靠坐标推算。字体加载报错（Failed to load font）可忽略。
4. 告诉业主：改完 Ctrl+S（或开 Settings → Editor → Auto Save Files），然后说一声「改好了」——文件保存不会唤醒我。
5. 读回：直接 `read` 那个 .excalidraw，看元素的 `text` / 新增元素 / `isDeleted`。

## 格式要点（Excalidraw 0.18，踩过的坑）

- 元素 `type` 是 `rectangle` / `ellipse` / `text` / `arrow` / `line` / `freedraw` / `frame`——不是 `rect`（写成 `rect` 整个元素消失、无报错）。
- 文件骨架：`{"type":"excalidraw","version":2,"source":"https://excalidraw.com","elements":[...],"appState":{"gridSize":null,"viewBackgroundColor":"#ffffff"},"files":{}}`。
- 多点箭头 `points` 相对 `x,y`，可为负；`roundness: null` 直角、`{"type":2}` 圆角。
- 箭头绑到图形：箭头 `startBinding/endBinding = {"elementId","focus":0,"gap":4}`，图形 `boundElements` 里加 `{"id":箭头id,"type":"arrow"}`——业主拖动图形时箭头跟着走。
- 文字不做容器绑定（估算字宽不准会被裁），自由文本 + 同一 `groupIds` 与图形成组即可拖动。
- 字体 `fontFamily: 5`（Excalifont / Xiaolai，插件自带的手写中文回退）；`2` 是无衬线。CJK 字宽 ≈ fontSize，行高 1.25。
