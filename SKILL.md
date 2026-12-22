---
name: auto-touch-skill
description: >-
  根据用户授权的 Android 设备采集，生成 AutoTouch 明文任务包 task_bundle
  （manifest.json、script.json、images、可选 files），并完成校验与打包。
  Generates a plaintext AutoTouch task_bundle from authorized Android device
  capture via ADB, then validates and packs it. Use when the user explicitly
  asks to create or edit AutoTouch automation scripts, click-image templates,
  click-node or click-text flows, groups/loops, text groups, or pack a task zip.
  Users import the zip in the App under 工具 → 任务包导入. Zip filename may follow the
  task name. Not for in-app runtime LLM actions.
license: MIT
compatibility: >-
  Needs a local shell, Python 3.10+, and file read/write. Device capture also
  needs adb. Offline init/validate/pack works without a phone. Works in Grok
  Build, Cursor, Claude Code, Codex, and other agents that can load SKILL.md
  and run commands.
metadata:
  version: "1.0.0"
disable-model-invocation: true
---

# AutoTouch Task Bundle Skill

产出明文 Public Schema 任务包。禁止 Fastjson `@type`、加密分享包、内部 Long id。  
`SKILL_ROOT` = 含本 `SKILL.md` 的目录。命令一律：

```bash
python3 "$SKILL_ROOT/scripts/tool.py" <command>
```

若 `python3 --version` 低于 3.10，改用本机的 `python3.12` 等 3.10+ 解释器。  
`--serial` / `ADB_SERIAL` 必须放在子命令**前面**：`python3 "$SKILL_ROOT/scripts/tool.py" --serial <id> dump-ui --query "登录"`。  
草稿写到**用户当前工作区** `./task_bundle/`。不要把 Skill 安装目录当成用户项目。交付时 `pack` 默认按 `taskName` 生成 zip，例如 `./微信签到.zip`；用户指定了文件名就用用户的。告诉用户明文 zip 路径，可在 App 的 **工具 → 任务包导入** 安装。App 认 zip 内容，文件名可以按任务命名。导入后仍要人工复查找图、节点和登录态。

## Token 纪律

本 Skill 按需加载。违反下面规则会明显增加 token，也会把隐私截图和完整控件树带进对话。

1. 只读本页路由列出的文件。不要一次读完全部 `references/`、playbook、examples。
2. 禁止阅读 `scripts/tool.py`、`scripts/schema_check.py`、`schemas/*.json`、`CHANGELOG.md`。命令说明以 [tool.md](references/tool.md) 为准，校验以 `validate` 输出为准。
3. 禁止把完整 `.capture/nodes.json`、uiautomator XML、截图像素、整个 `script.json` 贴进对话。控件字段用 `dump-ui --query` 的 stdout。
4. 截图只保存到 `.capture/screen.png`。需要看图时直接查看该文件，不要反复 `capture`，也不要把图片转成文字描述长文。
5. 同一轮只打开当前步骤需要的 1~3 个说明文件。`validate` 失败时按 error 的 `hint` / `doc` 回读对应页。
6. 对用户只汇报：做了什么、产出路径、是否通过校验、需要人工复查的项。

## 硬规则

1. 只写 bundle 内的 `manifest.json` + `script.json` + `images/` + 可选 `files/`。全屏截图和 dump 放 `.capture/`。
2. 字段英文 lowerCamelCase。`onSuccess` / `onFail` 必须是对象，见 [ir-schema.md](references/ir-schema.md)。
3. 未开放的 `actionType` 拒绝生成。完整 closed 名单见 [closed-actions.md](references/closed-actions.md)。
4. 写入前读 [constraints.md](references/constraints.md)。边界以该页为准。
5. 改完必须 `validate`；有 error 按报错里的 `hint` / `doc` 修，再 `validate`，通过后才 `pack`。
6. 仅操作用户授权设备。拒绝验证码绕过、支付、盗号、未授权自动化。
7. 点控件前先走 [choose-locator.md](references/playbooks/choose-locator.md)。`clickNode` / `scrollRow` / `extract.mode=node` / 节点条件必须先 `dump-ui --query`，字段从匹配节点抄；`depth` 写入 `nodeDepth`。`extract.mode=node` 还必须有稳定 `nodeId`。
8. 先 `doctor`。缺目标 App、成功标准或当前页时，用一条短消息问清，再采集。
9. OCR 路径必须显式写 `ocrMode`：`clickText` / `when.text` 写 `A` `B` `D`，包括使用 `varId` 时；`extract.mode=ocr` 写 `A` `B` `C` `D`。节点文字不要写。
10. 变量默认关联当前任务。用户明确要求全局变量时，才在该变量上写 `"scope": "global"`。
11. 新建变量必须按用途选类型。延时、循环、序号、滚动行只能建整数 `number`，不能建 `text`。坐标用 `position`，区域用 `area`，图片模板用 `picture`，数组和时间按用途建，见 [05-data-file.md](references/05-data-file.md)。
12. 结构绑定用 `var_*`；字符串插值用 `@{变量名}`。同一字段若有固定/随机/变量多种类型，只写一种，导入时按写出形态切运行时模式，见 [05-data-file.md](references/05-data-file.md)。

## 场景路由（先匹配意图，再读最少文件）

| 用户意图 | 必读 | 不要读 |
|----------|------|--------|
| 截区域 / 做点击图片模板 | [crop-click-image.md](references/playbooks/crop-click-image.md) → [02-vision-actions.md](references/02-vision-actions.md) 的 clickImage 节 | 03~05 与其它动作分册 |
| 点按钮 / 控件 / 文字 / 图标 / 坐标 | [choose-locator.md](references/playbooks/choose-locator.md) → 选中动作的分册节 | 未选中的分册 |
| 打开 App、签到、关弹窗、滑一下 | [simple-checkin.md](references/playbooks/simple-checkin.md)（内含定位步骤）→ 01 或 02 | 05 数据分册 |
| 打开页面并输入文字 | [form-input.md](references/playbooks/form-input.md) → [03-app-input.md](references/03-app-input.md) | 找图深页，除非定位页要求切图 |
| 打开网页 / 小程序 / 音量 / 震动 / 按键 / Toast | [03-app-input.md](references/03-app-input.md) 或 [01-touch-actions.md](references/01-touch-actions.md) 对应节 | 05 与找图深页 |
| 列表滚到某一项 | [scroll-list.md](references/playbooks/scroll-list.md) → 02 的 scrollRow 节 | 04 以外的结构说明 |
| 看到某图/字/色再执行 | [when-flow.md](references/playbooks/when-flow.md) → [04-structure.md](references/04-structure.md) | 条件公式 |
| 合并前 N 步为分组并循环 | [group-loop.md](references/playbooks/group-loop.md) | 其它 playbook |
| 多条话术 / 变量 / 文本组 / 提取 / HTTP / 脚本 | [text-group.md](references/playbooks/text-group.md) 或直接 [05-data-file.md](references/05-data-file.md) | 触控全集 |
| 按失败现象改脚本 | [fix-from-log.md](references/playbooks/fix-from-log.md) | 无现场时不要整份重写 |
| 修改已有 `script.json` | [edit-existing.md](references/playbooks/edit-existing.md) | 不要无故重编号 |
| 任意生成任务 | [ir-schema.md](references/ir-schema.md) + [constraints.md](references/constraints.md) + [choose-locator.md](references/playbooks/choose-locator.md)，再 [action-catalog.md](references/action-catalog.md) 跳到对应分册 | 全部 playbook |
| 工具命令 / 环境失败 | [tool.md](references/tool.md) | `scripts/tool.py` 源码 |
| 用户问安装、调用、交付物 | [usage.md](references/usage.md) | 动作分册与 Schema |
| 结构坑 | [pitfalls.md](references/pitfalls.md) | 边界数字以 constraints 为准 |
| 样例 | [examples/README.md](examples/README.md) 里与当前意图对应的一个目录 | 不要照抄示例里的估测坐标或 depth |

## 开放枚举

**结构**：`group`，`empty`，节点公共字段 `when`（图/文/色/节点，无公式）

**动作**：`click` `swipe` `gesture` `inputText` `openApp` `closeApp` `key` `toast` `clickImage` `clickContinue` `clickArea` `clickAreaRandom` `gestureMulti` `clickText` `clickColor` `clickNode` `scrollRow` `openWeb` `openWeMiniApp` `volume` `vibrate` `variable` `extract` `http` `script`

其余一律 closed。名单：[closed-actions.md](references/closed-actions.md)。字段表：[action-catalog.md](references/action-catalog.md)。

协议固定 `"protocolVersion": "1.1"`。manifest 与 script 都必须写，且保持一致。

坐标是采集分辨率下的**像素**，必须带 `resolution`。后续 App 导入再转内部比例；本 Skill 不要写 `0~1` 或百分比。

## 工作流 Checklist

```
- [ ] 解析 SKILL_ROOT；运行 doctor。Python < 3.10 先换解释器
- [ ] 采集任务：doctor 显示 deviceReady 后再 devices / info。多设备时后续命令加 --serial
- [ ] 离线改稿 / 校验 / 打包：可以没有手机，init 时给 --width --height
- [ ] 目标 App、要停在哪一页、成功标准不清楚时，先问用户一句
- [ ] tool.py init ./task_bundle --task-name "..."
- [ ] 读 constraints.md，再按场景路由读 playbook + 对应分册
- [ ] 需要画面：capture 到 ./task_bundle/.capture/screen.png；页面没变就复用这张图
- [ ] 需要点控件：choose-locator → dump-ui --query "<目标>" -o ./task_bundle/.capture/nodes.json；只用 stdout 里的匹配节点
- [ ] 需要模板：看截图后 crop 到 images/，把返回的 imagePath 与 searchRegion 写入 clickImage
- [ ] 需要颜色：color 读取 #RRGGBB 再写 clickColor
- [ ] 写/改 script.json；已有节点优先 patch --id，不要无故重编号
- [ ] tool.py validate ./task_bundle ；失败则按每条 error 的 hint/doc 修复
- [ ] tool.py pack ./task_bundle ；默认写出 `<taskName>.zip`。用户指定了 zip 名时再加 `-o`
- [ ] 告诉用户：明文 zip 已生成及完整路径，可在 App「工具 → 任务包导入」安装；列出人工复查项（登录、验证码、随机弹窗、找图、节点）
```

Cloud Agent、远程 SSH 会话通常接不到本机 USB。没有 adb 设备时只做离线起草、`validate`、`pack`，并明确告诉用户采集要在已连手机的本机 Agent 上做。

## 设备约定

细节以 [tool.md](references/tool.md) 为准。

- 多设备必须 `--serial` 或 `ADB_SERIAL`
- 先 `info`，再写坐标；横竖屏变化后重新 `info` + `capture`
- `dump-ui` 必须带 `--query`；depth 根为 **1**
- `-o` 保存完整树给 `validate`；对话里只使用匹配结果
- 包名用 `packages` 或 `current-app`，不要写应用显示名
- 用户需把手机停在目标页，并保持亮屏、已授权 USB 调试

## 增量修改

用户说「把第 3 步改成点图 / 前 2 步合成一组循环」时：改已有 `script.json`，保留未改节点的 id。优先 `tool.py patch`。详见 edit-existing / group-loop。

## 更多

- 用户安装与怎么提问：[README.md](README.md)、[references/usage.md](references/usage.md)
- 协议：[references/ir-schema.md](references/ir-schema.md)
- 边界：[references/constraints.md](references/constraints.md)
- 分册索引：[references/action-catalog.md](references/action-catalog.md)
- closed：[references/closed-actions.md](references/closed-actions.md)
- 定位选择：[references/playbooks/choose-locator.md](references/playbooks/choose-locator.md)
- 样例：[examples/README.md](examples/README.md)
