# Changelog

Skill 版本与 `protocolVersion` 分开记录。当前 Skill 为 `1.0.0`，协议固定为 `1.1`。

Skill version is tracked separately from `protocolVersion`. Current skill version is `1.0.0`; protocol stays `1.1`.

## Unreleased

- 区域右下允许贴到分辨率边，满屏可写 `[0,0,width,height]`；点坐标仍须 `x < width`。分辨率高上限改为 `9999`，与 App 任务分辨率编码对齐
- Region right/bottom may sit on the resolution edge, including full-screen `[0,0,width,height]`; point coordinates still require `x < width`. Height max is now `9999` to match App job resolution encoding
- 任务包页增加共享文件夹：导入导出可走固定目录，方便和 Agent 共用 zip
- Task bundle page adds a shared folder so import and export can reuse one directory with the Agent
- 公开协议增加 `taskId`：新建为 `0`，App 导出时带回本机任务 id；再导入时非 0 且本机仍有该任务则先询问再覆盖原任务
- Public protocol adds `taskId`: `0` for new bundles; App export writes the local job id, and reimport asks before updating that job when it still exists
- 改已有任务时必须保留 `taskId` 与公开 id
- Keep `taskId` and public ids when editing an exported bundle
- 拆开变量绑定与数据动作说明；条件、找字、节点步骤收回对应分册
- Split variable binding from data actions, and folded condition, click-text, and node steps back into their volumes
- 说明书按阶段加载：收紧总控、切断页眉互链，重复规则收回对应正文页
- Skill docs now load by stage: shorter entry page, fewer cross-links, and one home page per rule
- 分组循环步骤写明次数支持固定 `count`、随机 `min`/`max`、以及按 `varId` 关联的整数 number 变量
- Group-loop instructions now require choosing fixed `count`, random `min`/`max`, or an integer number `varId`
- README 与使用说明写明 Grok Build / Cursor / Claude Code / Codex 的安装目录和点名方式
- README and usage now list install paths and invocation for Grok Build, Cursor, Claude Code, and Codex
- `pack` 默认按任务名生成 zip，例如 `微信签到.zip`；App 导入认 zip 内容
- `pack` defaults to a zip named after the task, such as `微信签到.zip`; the App imports by zip contents
- 公开协议开放 `position` `area` `picture` `textArray` `numberArray` `time` `timeNow`，动作用变量时按类型切运行时模式
- Public protocol now includes position, area, picture, array, and time variables; actions switch runtime modes from the written form
- 新建变量按用途选类型：延时、循环、序号、滚动行必须是整数 number，不能建成 text
- Create variables with the type the field needs: delay, loop, index, and scroll-row require integer number, not text
- 变量默认关联当前任务；仅当用户明确要求全局变量时写 `scope: global`
- Variables default to the current job; write `scope: global` only when the user explicitly asks for a global variable
- 字符串字段可用 `@{变量名}` 插值；结构绑定仍用 `var_*`
- String fields may interpolate `@{name}`; structural bindings still use `var_*`
- 延时、循环、序号以及输入/找字/打开网页/滚动行按取值类型区分固定值、随机值和 `var_*`，混写会被拒绝
- Delay, loop, match index, input, click-text, open-web, and scroll-row distinguish fixed, random, and `var_*` forms; mixed types are rejected

## 1.0.0 — 2026-12-22

首个公开版本。First public release.

- 根据授权 Android 设备采集，生成明文 `task_bundle`：`manifest.json`、`script.json`、`images/`、可选 `files/`
- Generate a plaintext `task_bundle` from authorized Android capture
- 支持点击、滑动、手势、找图、找字、找色、节点、打开 App、提取、变量、HTTP、脚本，以及图/文/色/节点 `when` 条件
- Supports tap, swipe, gesture, image/text/color/node actions, app open, extract, variables, HTTP, script, and when conditions
- OCR 路径必须显式写 `ocrMode`：`clickText` / `when.text` 为 `A` `B` `D`；`extract.mode=ocr` 为 `A` `B` `C` `D`
- OCR paths must set `ocrMode` explicitly: `A` `B` `D` for `clickText` / `when.text`; `A` `B` `C` `D` for `extract.mode=ocr`
- 提供 `doctor`、采集、校验、打包工具，以及 Cursor / Grok 插件市场文件
- Ships doctor, capture, validate, and pack tools, plus Cursor / Grok marketplace files
- 明文 zip 可在 App「工具 → 任务包导入」安装
- Import the plaintext zip in the App from Tools → Task bundle import
