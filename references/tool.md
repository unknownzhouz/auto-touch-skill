# tool.py 命令

`SKILL_ROOT` 是含 `SKILL.md` 的目录。解释器需要 Python 3.10+。多设备时把 `--serial <id>` 放在**子命令前面**，或设置 `ADB_SERIAL`。

设备约定：

- 先 `info`，再写坐标；横竖屏变化后重新 `info` + `capture`
- `dump-ui` 必须带 `--query`；depth 根为 **1**
- `-o` 保存完整树给 `validate`；对话里只使用匹配结果
- 包名用 `packages` 或 `current-app`，不要写应用显示名
- 用户需把手机停在目标页，并保持亮屏、已授权 USB 调试

先跑环境检查：

```bash
python3 "$SKILL_ROOT/scripts/tool.py" doctor
python3 "$SKILL_ROOT/scripts/tool.py" doctor --need-device
```

`doctor` 输出一行 JSON：Python、Pillow、adb、设备、是否可离线、是否可采集。默认没有手机也返回 0，只要 Python 可用。`--need-device` 在没有已授权设备时返回 1。

常用命令：

```bash
python3 "$SKILL_ROOT/scripts/tool.py" devices
python3 "$SKILL_ROOT/scripts/tool.py" --serial <id> info
python3 "$SKILL_ROOT/scripts/tool.py" current-app
python3 "$SKILL_ROOT/scripts/tool.py" packages calculator
python3 "$SKILL_ROOT/scripts/tool.py" init ./task_bundle --task-name "每日签到"
python3 "$SKILL_ROOT/scripts/tool.py" capture -o ./task_bundle/.capture/screen.png
python3 "$SKILL_ROOT/scripts/tool.py" dump-ui --query "登录" -o ./task_bundle/.capture/nodes.json
# 同时会把原始 XML 存到 ./task_bundle/.capture/uidump.xml
python3 "$SKILL_ROOT/scripts/tool.py" crop -i ./task_bundle/.capture/screen.png -o ./task_bundle/images/act_signin.png --left 200 --top 800 --right 360 --bottom 920
python3 "$SKILL_ROOT/scripts/tool.py" color -i ./task_bundle/.capture/screen.png --x 240 --y 860
python3 "$SKILL_ROOT/scripts/tool.py" gesture --points "540,1600;540,900;540,500" --duration 450
python3 "$SKILL_ROOT/scripts/tool.py" patch ./task_bundle --id act_tap --merge '{"delayMs":300}'
python3 "$SKILL_ROOT/scripts/tool.py" validate ./task_bundle
python3 "$SKILL_ROOT/scripts/tool.py" pack ./task_bundle
```

`validate` / `pack` / `init --width` / `patch` / `doctor` 不依赖真机。`crop` / `color` 需要 Pillow。交付以 `validate` 为准。`pack` 只打入 `manifest.json`、`script.json`、`images/`、`files/`。用户没写的 App 默认值，`pack` 会补进 `script.json`，例如找图 `threshold: 0.85`、条件找色 `0.85`、点击找色 `0.95`。补完后会再校验一次；补出来的字段若不能导入，pack 失败。`init` 默认 `launchType` 为 `immediate`；需要先回桌面时加 `--launch-type homeFirst`，或事后 `patch --merge-script '{"launchType":"homeFirst"}'`。

不写 `-o` 时，`pack` 在 bundle 的上一级目录写出 `<taskName>.zip`。任务名里的 `\ / : * ? " < > |` 会换成 `_`。需要固定路径时：

```bash
python3 "$SKILL_ROOT/scripts/tool.py" pack ./task_bundle -o ./计算器计算12加34.zip
```

无设备时初始化：

```bash
python3 "$SKILL_ROOT/scripts/tool.py" init ./task_bundle --task-name "离线草稿" --width 1080 --height 2400 --dpi 480
```

已有 uiautomator XML 时可跳过真机：

```bash
python3 "$SKILL_ROOT/scripts/tool.py" dump-ui -i ./task_bundle/.capture/uidump.xml --query "登录"
```

## 输出怎么接到下一步

| 命令 | 把这些字段写入脚本 |
|------|-------------------|
| `info` | `manifest` / `script` 的 `resolution` `dpi` `orientation` |
| `capture` | 截图落到 bundle 内时，工具按截图像素对齐 `resolution` |
| `crop` | `imagePath`、`searchRegion` |
| `color` | `clickColor.color` |
| `dump-ui` | 只用 stdout 匹配节点的 `clickNodeDraft`、`scrollRowDraft` 或 `extractNodeDraft`；`nodeDepth` 已填好 |
| `current-app` / `packages` | `openApp.packageName` |
| `gesture` | `gesture.points` |
| `patch` | 按 id 改已有节点，改完自动 `validate` |

## dump-ui

给 `clickNode` / `scrollRow` / 节点条件 / `extract.mode=node` 用。节点含：

`depth, nodeDepth, packageName, nodeClass, nodeId, nodeText, nodeDesc, clickable, scrollable, bounds, clickNodeDraft?, scrollRowDraft?, extractNodeDraft?`

- 必须带 `--query`。不带 query 时 stdout 只给数量和 hint，不打印节点
- 默认最多打印 12 个匹配节点；需要更多时再加 `--limit`
- `-o` 落盘完整未过滤树，供 `validate` 对照。不要把该文件整份读进对话
- `depth` 与 `nodeDepth` 相同，根节点为 **1**
- dump 为空或游戏页：改用 `clickImage` / `clickText`

## patch

增量改 `script.json`，保留未点名节点的 id。

```bash
python3 "$SKILL_ROOT/scripts/tool.py" patch ./task_bundle --id act_tap --merge '{"delayMs":300}'
python3 "$SKILL_ROOT/scripts/tool.py" patch ./task_bundle --delete act_old
python3 "$SKILL_ROOT/scripts/tool.py" patch ./task_bundle --append '{"itemType":"action","id":"act_home","actionType":"key","keyCode":"home"}' --after act_tap
```

`--replace` 整节点替换。`--merge-script` 只改 `taskName` / `description` / `launchType` / `resolution` / `dpi`。协议固定 `1.1`，不要改。默认改完会 `validate`。

## validate

先跑 JSON Schema，再跑语义校验。每行一条 JSON：`level`、`message`，error 另带 `code`、`hint`、`doc`。存在 `error` 时退出码 1。`warning` 不阻止 pack。按 `hint` 改，按 `doc` 回读对应页。

新建包（`taskId` 为 `0` 或省略）以及 `--strict`：节点动作必须有 `.capture/nodes.json`，字段对不上 dump 也是 error。

**App 导出包兼容模式**：`script.taskId > 0` 且未加 `--strict` 时，App 能保存、导入只警告的值降为 `warning`，`code` 为 `APP_VALUE`。例如手势少于 2 点、连点按下大于间隔、空文本、找色无区域、区域点击缺步长、越界坐标、缺 `.capture/nodes.json` 或旧节点对不上当前 dump。用户没点名的步骤原样保留，不要为了消 warning 去改。你新写或改动的步骤仍按 constraints.md 写成合规值；新加或改动的节点仍要先 `dump-ui`。closed 动作、缺图、悬空 `goto`、未知字段、类型错误仍是 error。`validate --strict` / `pack --strict` 强制按写作规范校验。

对用户只需说通过或列出 error 的 `message` / `hint`，不要复述整份校验日志以外的源码。

## 常见失败

| 现象 | 处理 |
|------|------|
| `python3` 低于 3.10 | 安装或选用 Python 3.10+ |
| `adb not found` | 安装 platform-tools 并加入 PATH |
| `unauthorized` | 手机上点允许 USB 调试 |
| `multiple devices` | 子命令前加 `--serial` |
| `Pillow required` | `pip install -r requirements.txt` |
| dump count=0 | 改找图/找字 |
| screenshot size differs | capture 到 bundle 内会自动按截图像素对齐 resolution |
| Cloud Agent 无设备 | 只做离线步骤，采集改到已连手机的本机 Agent |
