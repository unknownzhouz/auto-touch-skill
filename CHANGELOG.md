# Changelog

Skill 版本与 `protocolVersion` 分开记录。当前 Skill 为 `1.1.0`，协议固定为 `1.1`。

Skill version is tracked separately from `protocolVersion`. Current skill version is `1.1.0`; protocol stays `1.1`.

## Unreleased

- 开放 15 种动作：`slide` `mergeSlide` `clickFeature` `gestureGroup` `multiJump` `globalMonitor` `countdown` `listenNotify` `dialogTip` `excelRead` `excelWrite` `email` `shareFile` `playSound` `ai`。字段按分册拆开：`clickFeature` 在 02，`gestureGroup` 在 01，`playSound` 在 03，拖拽在 `06-slide.md`，分流/监听在 `07-flow.md`，弹窗表单在 `08-dialog.md`，文件邮件在 `09-files.md`，任务里的大模型在 `10-ai.md`。样例按意图拆成小目录；`examples/ext-actions` 只给测试对照
- Opened 15 action types (listed above). Fields are split by booklet: `clickFeature` in 02, `gestureGroup` in 01, `playSound` in 03, drag in `06-slide.md`, flow/listen in `07-flow.md`, dialog form in `08-dialog.md`, files/mail in `09-files.md`, in-job AI in `10-ai.md`. Examples are small per intent; `examples/ext-actions` is only for tests
- `key` 支持 `count` `intervalMs`；`http` 支持 `parses` `retryCount` `raw`，`json` 的字符串 `body` 必须是 JSON 对象，导入后按字段编码；`raw: true` 保存完整响应；`when` 支持 `match: "expr"` + `expr` 公式
- `key` gains `count` / `intervalMs`; `http` gains `parses` / `retryCount` / `raw`; JSON string `body` must be a JSON object and is encoded by field after import; `raw: true` stores the full response; `when` supports `match: "expr"` with `expr`
- closed 名单只剩 `matchSlide` `timer` `remote` `subJob` 等
- Closed list now only covers `matchSlide`, `timer`, `remote`, `subJob` and a few point/parse variants
- `pack` 不再给多指 `gesture` 手指写入 `reverse`。该字段只属于独立 `gesture` 动作；多指轨迹会补 `duration: 400` 和 `delayMs: 0`。补默认值后会再校验一次，避免打出 App 拒收的包
- `pack` no longer writes `reverse` on multi-touch `gesture` fingers. That field belongs only to standalone `gesture` actions; multi-touch paths get `duration: 400` and `delayMs: 0`. Defaults are validated again so pack cannot emit a zip the App rejects
- 标题和描述统一用「自动按键点击」和「任务包」；GitHub 简介、插件描述、SKILL 标题不再写 AutoTouch、明文、Public Schema
- Titles and descriptions now use 自动按键点击 and 任务包; GitHub About, plugin descriptions, and the SKILL title no longer say AutoTouch, plaintext, or Public Schema
- Grok Build / Cursor 插件清单补上 App 图标：`assets/logo.png`
- Grok Build / Cursor plugin manifests now reference the App icon at `assets/logo.png`
- 用户可见名称从 AutoTouch 改为「自动按键点击」；Skill 目录名、点名方式和仓库地址仍用 `auto-touch-skill`
- User-facing name changed from AutoTouch to 自动按键点击; skill folder, invoke name, and repository URL stay `auto-touch-skill`
- Codex 显示名改为「自动按键点击 Skill」；LICENSE 版权署名改为 unknownzhouz
- Codex display name is now 自动按键点击 Skill; LICENSE copyright is now unknownzhouz
- 用户文档去掉 `taskId`、协议版本、草稿内部文件名等内部说法，改用导入后能看到、能操作的说明
- User docs drop internal terms such as `taskId`, protocol version, and draft filenames, and describe what users can see and do after import
- 写明任务启动类型：先打开应用或从桌面开始用 `homeFirst`（App「从Home启动」），从当前界面开始用 `immediate`（App「自行选择」）
- Document launch type: use `homeFirst` (App 「从Home启动」) when the job opens an app or should start from the home screen, and `immediate` (App 「自行选择」) when it should start from the current screen
- README 示例改为可自动换行的段落，并写明打开计算器也是任务动作，同时补上条件清除、分组点击、点等号和核对结果 46
- README examples now wrap as a paragraph, treat opening Calculator as a job action, and cover clearing by condition, grouped taps, tapping equals, and checking the result 46
- README 把配套应用「自动按键点击」做成下载链接，并说明也可以通过应用商店下载使用
- README now links the 自动按键点击 name to the download page and notes that the App can also be installed from an app store
- 合并后的校验和再导入说明对齐：兼容模式下缺 dump 是 warning；再导入可覆盖或另存为新任务；用户文档补上覆盖时的文本组和全局变量行为
- Post-merge validate and reimport docs aligned: missing dump is a warning in compatibility mode; reimport can overwrite or save as a new job; user docs now mention overlay text-group and global-variable behavior
- 自动按键点击的默认共享文件夹改为 `/sdcard/自动按键点击Agent任务包/`，与 App 显示名一致
- The default shared folder for 自动按键点击 is now `/sdcard/自动按键点击Agent任务包/`, matching the App display name
- App 导出包（`taskId > 0`）的 `validate` / `pack` 进入兼容模式：App 能保存的原值（手势少于 2 点、按下大于间隔、空文本、找色无区域、缺步长、越界坐标、缺 dump 等）降为 `APP_VALUE` warning；导入会失败的问题仍是 error。`--strict` 强制按写作规范
- App-exported bundles (`taskId > 0`) validate and pack in compatibility mode: values the App can save (one-point gestures, press longer than interval, empty text, color match without a region, missing steps, out-of-bounds points, missing dump, etc.) become `APP_VALUE` warnings; import blockers stay errors. `--strict` forces authoring rules
- 空文本只报 `text must be non-empty`，不再同时报“只能写一种”
- Empty text now reports only `text must be non-empty`, not the exclusivity error too
- 再导入可选「另存为新任务」；覆盖导入不改动其它任务共用的文本组；全局文本/数值变量只更新名称和默认值
- Reimport can save as a new task; overlay import leaves text groups shared with other tasks untouched; global text/number variables only update the name and default value
- 安装说明改为优先用产品内导入，克隆到用户级目录作为备选；项目级目录只在需要绑定时使用
- Install docs now prefer in-product import, with cloning into a user-level directory as the fallback; project-level directories are only for tying the Skill to one repository
- 用户文档示例改为「打开计算器计算 12+34」，并改写含糊、职责不清的句子；写明 Skill 只在电脑上生成任务包
- User-doc examples now use “open Calculator and compute 12+34”, and vague or role-unclear sentences were rewritten; docs now state that the Skill only generates the bundle on the computer
- 用户文档收紧表述：合并环境与前提、去掉平台赘述和重复往返说明；README.en / usage / SKILL / tool 与 doctor 提示同步
- User docs use a tighter tone: merged prerequisites, dropped platform tangents and repeated zip round-trip prose; README.en, usage, SKILL, tool, and doctor hints aligned
- README 改成完整的中文使用说明，并补上英文版；`usage.md` 收成 Agent 追问时的短页
- README is now a full Chinese usage guide, with an English version; `usage.md` is a short page for Agent follow-up questions
- README 开头写明配套应用是「自动按键点击」，后文简称 App
- README now names the companion App as 自动按键点击 once, then calls it the App
- README 按真实使用改了电脑生成、手机导入运行、底部「工具 → 任务包」、共享目录名和 zip 往返
- README now matches the real flow: generate on the computer, import and run on the phone, use bottom 工具 → 任务包, the real shared-folder name, and zip round-trip
- 再按原生编辑器核对限制：滑动时长只要求填写；条件列表可空；找色必须有限制区域或指定点；延时可保存任意整数
- Limits rechecked against native editors: swipe duration only needs to be filled; condition lists may be empty; color match needs a region or a point; delay may be any integer
- 限制按原生编辑器再核一遍：匹配序号可保存任意整数；找图类按下不再按默认 100 ms 拒绝；节点编辑只强制类名；OCR 省略时按默认模型 A
- Limits were rechecked against native editors: match index may be any integer; recognition press duration is not rejected against a default 100 ms interval; node editors only require class name; omitted OCR mode falls back to A
- 用户没指定匹配度、按下时长、检查次数等 App 默认值时，Skill 生成和 `pack` 会写入原生默认值；条件找色默认 `0.85`，点击找色默认 `0.95`，滑动默认 `1000`
- When the user omits App defaults such as match threshold, press duration, or check count, Skill authoring and `pack` now write the native values. Condition color defaults to `0.85`, click-color to `0.95`, and swipe duration to `1000`
- Skill 写作仍要求手势至少 2 点等可运行约束；App 导入改为只要能落成原生任务就收下，运行失败的值只 warning。空区域、空文本、模型 C、越界坐标导出也不再被导入闸门改写
- Skill authoring still requires runnable values such as at least 2 gesture points; App import now accepts any bundle that can become a native job, and only warns on values that fail at runtime. Empty regions, empty text, OCR mode C, and out-of-bounds coordinates are kept instead of being rewritten at import
- 导入与 Skill 校验按原生编辑器对齐：点坐标允许 `x = width`，相似度允许 `1.0`，按下可等于间隔，HTTP 超时按 `1 ~ 50000`，并支持多层分组与空任务往返
- Import and Skill validation now follow native editors: point coordinates may equal `width`, threshold may be `1.0`, press duration may equal the interval, HTTP timeout follows `1 ~ 50000`, and nested or empty groups can round-trip
- 导入校验只保留 App 引擎和编码真正卡住的限制，去掉节点数、循环、检查次数、图片大小、脚本 20000 字等额外上限，避免原生任务往返导入失败
- Import validation now keeps only limits the App engine and resolution encoding actually enforce, and drops extra caps such as node count, loop count, check count, image size, and 20000-character scripts so native jobs can round-trip
- 区域右下允许贴到分辨率边，满屏可写 `[0,0,width,height]`。分辨率宽高上限都是 `9999`，与 App 任务分辨率编辑对齐
- Region right/bottom may sit on the resolution edge, including full-screen `[0,0,width,height]`. Width and height max are both `9999` to match the App resolution editor
- 任务包页增加共享文件夹：导入导出可走固定目录，方便和 Agent 共用 zip
- Task bundle page adds a shared folder so import and export can reuse one directory with the Agent
- 公开协议增加 `taskId`：新建为 `0`，App 导出时带回本机任务 id；再导入时非 0 且本机仍有该任务则询问覆盖原任务，或另存为新任务
- Public protocol adds `taskId`: `0` for new bundles; App export writes the local job id, and reimport asks whether to overwrite that job or save as a new job when it still exists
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
