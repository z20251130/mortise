# Orca 画布编辑与自检

`stablyai.orca-excalidraw` 扩展只提供编辑器、不提供工具：直接读写磁盘上的 `.excalidraw` 文件，画布实时反映文件变化。

**打开。** `orca plugin open stablyai.orca-excalidraw --editor '<绝对路径>'`。打开不在任何已登记项目里的文件时，Orca 会把其所在位置永久登记为项目（`orca repo list` 可见，无 CLI 移除）；挂需求的画布落需求夹 `assets/`（位于已登记仓库内），不会触发新登记。**绝不对需求夹 `tmp/` 里的文件运行 `orca plugin open`**——`tmp/` 存的是用完即弃的临时物，不是供双方共同涂改并留档的画布；要共同涂改的画布一律落 `assets/` 再打开。

**自检截图。** `orca plugin shot stablyai.orca-excalidraw --editor '<绝对路径>' --width 2400 --height 2000 --out '<临时截图路径>'`；输出按章程落需求夹 `tmp/`，看完即弃。已知行为：视口聚焦内容中部，底部元素需另截或按坐标核对；字体加载报错 `Failed to load font` 可忽略。

**保存不唤醒。** 对方改完须按 `Ctrl+S`，或在设置 → 编辑器开启自动保存（Auto Save Files）后在对话里告知，再读回文件。
