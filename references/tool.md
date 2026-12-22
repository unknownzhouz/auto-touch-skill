# tool.py 命令

`SKILL_ROOT` 是含 `SKILL.md` 的目录。多设备时把 `--serial <id>` 放在**子命令前面**，或设置 `ADB_SERIAL`。

```bash
python "$SKILL_ROOT/scripts/tool.py" devices
python "$SKILL_ROOT/scripts/tool.py" --serial <id> info
python "$SKILL_ROOT/scripts/tool.py" current-app
python "$SKILL_ROOT/scripts/tool.py" packages wechat
python "$SKILL_ROOT/scripts/tool.py" init ./task_bundle --task-name "每日签到"
python "$SKILL_ROOT/scripts/tool.py" capture -o ./task_bundle/.capture/screen.png
python "$SKILL_ROOT/scripts/tool.py" dump-ui --query "登录" -o ./task_bundle/.capture/nodes.json
# 同时会把原始 XML 存到 ./task_bundle/.capture/uidump.xml
python "$SKILL_ROOT/scripts/tool.py" crop -i ./task_bundle/.capture/screen.png -o ./task_bundle/images/act_signin.png --left 200 --top 800 --right 360 --bottom 920
python "$SKILL_ROOT/scripts/tool.py" color -i ./task_bundle/.capture/screen.png --x 240 --y 860
python "$SKILL_ROOT/scripts/tool.py" gesture --points "540,1600;540,900;540,500" --duration 450
python "$SKILL_ROOT/scripts/tool.py" patch ./task_bundle --id act_tap --merge '{"delayMs":300}'
python "$SKILL_ROOT/scripts/tool.py" validate ./task_bundle
python "$SKILL_ROOT/scripts/tool.py" pack ./task_bundle -o ./task_bundle.zip
```

`validate` / `pack` / `init --width` / `patch` 不依赖真机。`crop` / `color` 需要 Pillow。交付以 `validate` 为准。`pack` 只打入 `manifest.json`、`script.json`、`images/`、`files/`。

无设备时初始化：

```bash
python "$SKILL_ROOT/scripts/tool.py" init ./task_bundle --task-name "离线草稿" --width 1080 --height 2400 --dpi 480
```

已有 uiautomator XML 时可跳过真机：

```bash
python "$SKILL_ROOT/scripts/tool.py" dump-ui -i ./task_bundle/.capture/uidump.xml --query "登录"
```

## 输出怎么接到下一步

| 命令 | 把这些字段写入脚本 |
|------|-------------------|
| `info` | `manifest` / `script` 的 `resolution` `dpi` `orientation` |
| `capture` | 截图落到 bundle 内时，工具按截图像素对齐 `resolution` |
| `crop` | `imagePath`、`searchRegion` |
| `color` | `clickColor.color` |
| `dump-ui` | 粘贴节点的 `clickNodeDraft` 或 `scrollRowDraft`；`nodeDepth` 已填好 |
| `current-app` / `packages` | `openApp.packageName` |
| `gesture` | `gesture.points` |
| `patch` | 按 id 改已有节点，改完自动 `validate` |

## dump-ui

给 `clickNode` / `scrollRow` / 节点条件 / `extract.mode=node` 用。节点含：

`depth, nodeDepth, packageName, nodeClass, nodeId, nodeText, nodeDesc, clickable, scrollable, bounds, clickNodeDraft?, scrollRowDraft?`

- `depth` 与 `nodeDepth` 相同，根节点为 **1**
- `--query` 按文字 / id / class / desc / 包名过滤阅读结果
- `-o` 落盘的是完整未过滤树，供 `validate` 对照
- dump 为空或游戏页：改用 `clickImage` / `clickText`

## patch

增量改 `script.json`，保留未点名节点的 id。

```bash
python "$SKILL_ROOT/scripts/tool.py" patch ./task_bundle --id act_tap --merge '{"delayMs":300}'
python "$SKILL_ROOT/scripts/tool.py" patch ./task_bundle --delete act_old
python "$SKILL_ROOT/scripts/tool.py" patch ./task_bundle --append '{"itemType":"action","id":"act_home","actionType":"key","keyCode":"home"}' --after act_tap
```

`--replace` 整节点替换。`--merge-script` 只改 `taskName` / `description` / `launchType` / `resolution` / `dpi` / `protocolVersion`。默认改完会 `validate`。

## validate

先跑 JSON Schema，再跑语义校验。每行一条 JSON：`level`、`message`，error 另带 `code`、`hint`、`doc`。存在 `error` 时退出码 1。`warning` 不阻止 pack。按 `hint` 改，按 `doc` 回读对应页。节点动作必须有 `.capture/nodes.json`，字段对不上 dump 也是 error。

## 常见失败

| 现象 | 处理 |
|------|------|
| `adb not found` | 安装 platform-tools 并加入 PATH |
| `unauthorized` | 手机上点允许 USB 调试 |
| `multiple devices` | 子命令前加 `--serial` |
| `Pillow required` | `pip install -r requirements.txt` |
| dump count=0 | 改找图/找字 |
| screenshot size differs | capture 到 bundle 内会自动按截图像素对齐 resolution |
