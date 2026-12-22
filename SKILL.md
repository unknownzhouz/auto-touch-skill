---
name: auto-touch-task-bundle
description: >-
  Generates a plaintext AutoTouch task_bundle from authorized Android device
  capture via ADB: manifest.json, script.json, images, optional files, then
  validate and pack. Use when the user explicitly asks to create or edit
  AutoTouch automation scripts, click-image templates, click-node or click-text
  flows, groups/loops, text groups, or pack a task zip. App import UI is not
  wired yet; the App-side compiler can parse the plaintext bundle. Not for
  in-app runtime LLM actions.
disable-model-invocation: true
---

# AutoTouch Task Bundle Skill

产出明文 Public Schema 任务包。禁止 Fastjson `@type`、加密分享包、内部 Long id。  
`SKILL_ROOT` = 含本 `SKILL.md` 的目录。命令一律：

```bash
python "$SKILL_ROOT/scripts/tool.py" <command>
```

`--serial` / `ADB_SERIAL` 必须放在子命令**前面**：`python "$SKILL_ROOT/scripts/tool.py" --serial <id> dump-ui`。  
产出写到用户工作区 `./task_bundle/`。交付时说明明文 zip 已生成。App 导入界面尚未接入；需要解析时走 App 侧编译器，导入后仍要人工复查找图、节点和登录态。

## 硬规则

1. 只写 bundle 内的 `manifest.json` + `script.json` + `images/` + 可选 `files/`。全屏截图和 dump 放 `.capture/`。
2. 字段英文 lowerCamelCase。`onSuccess` / `onFail` 必须是对象，见 [ir-schema.md](references/ir-schema.md)。
3. 未开放的 `actionType` 拒绝生成。完整 closed 名单见 [closed-actions.md](references/closed-actions.md)。
4. 写入前读 [constraints.md](references/constraints.md)。边界以该页为准。
5. 改完必须 `validate`；有 error 按报错里的 `hint` / `doc` 修，再 `validate`，通过后才 `pack`。
6. 仅操作用户授权设备。拒绝验证码绕过、支付、盗号、未授权自动化。
7. 点控件前先走 [choose-locator.md](references/playbooks/choose-locator.md)。`clickNode` / `scrollRow` / 节点条件必须先 `dump-ui`，字段从 dump 抄；`depth` 写入 `nodeDepth`。
8. 勿一次读完全部 playbook / 分册。按下面路由只读列出的文件。

## 场景路由（先匹配意图，再读最少文件）

| 用户意图 | 必读 | 不要读 |
|----------|------|--------|
| 截区域 / 做点击图片模板 | [crop-click-image.md](references/playbooks/crop-click-image.md) → [02-vision-actions.md](references/02-vision-actions.md) 的 clickImage 节 | 03~05 与其它动作分册 |
| 点按钮 / 控件 / 文字 / 图标 / 坐标 | [choose-locator.md](references/playbooks/choose-locator.md) → 选中动作的分册节 | 未选中的分册 |
| 打开 App、签到、关弹窗、滑一下 | [simple-checkin.md](references/playbooks/simple-checkin.md)（内含定位步骤）→ 01 或 02 | 05 数据分册 |
| 打开页面并输入文字 | [form-input.md](references/playbooks/form-input.md) → [03-app-input.md](references/03-app-input.md) | 找图深页，除非定位页要求切图 |
| 列表滚到某一项 | [scroll-list.md](references/playbooks/scroll-list.md) → 02 的 scrollRow 节 | 04 以外的结构说明 |
| 看到某图/字/色再执行 | [when-flow.md](references/playbooks/when-flow.md) → [04-structure.md](references/04-structure.md) | 条件公式 |
| 合并前 N 步为分组并循环 | [group-loop.md](references/playbooks/group-loop.md) | 其它 playbook |
| 多条话术 / 变量 / 文本组 | [text-group.md](references/playbooks/text-group.md) → [05-data-file.md](references/05-data-file.md) | 触控全集 |
| 按失败现象改脚本 | [fix-from-log.md](references/playbooks/fix-from-log.md) | 无现场时不要整份重写 |
| 修改已有 `script.json` | [edit-existing.md](references/playbooks/edit-existing.md) | 不要无故重编号 |
| 任意生成任务 | [ir-schema.md](references/ir-schema.md) + [constraints.md](references/constraints.md) + [choose-locator.md](references/playbooks/choose-locator.md)，再 [action-catalog.md](references/action-catalog.md) 跳到对应分册 | 全部 playbook |
| 工具命令 | [tool.md](references/tool.md) | `scripts/tool.py` 源码 |
| 结构坑 | [pitfalls.md](references/pitfalls.md) | 边界数字以 constraints 为准 |
| 样例 | [examples/README.md](examples/README.md) | 不要照抄示例里的估测坐标或 depth |

## 开放枚举

**结构**：`group`，`empty`，节点公共字段 `when`（图/文/色/节点，无公式）

**v1**：`click` `swipe` `gesture` `inputText` `openApp` `closeApp` `key` `toast` `clickImage`

**v2**：`clickContinue` `clickArea` `clickAreaRandom` `gestureMulti` `clickText` `clickColor` `clickNode` `scrollRow` `openWeb` `openWeMiniApp` `volume` `vibrate` `variable` `extract` `http` `script`

其余一律 closed。名单：[closed-actions.md](references/closed-actions.md)。字段表：[action-catalog.md](references/action-catalog.md)。

协议：新建任务用 `"protocolVersion": "1.1"`。仅含 v1 动作的旧包可继续 `"1.0"`。v2 动作、`when`、`variables`、`textGroups` 必须用 `1.1`。

坐标是采集分辨率下的**像素**，必须带 `resolution`。后续 App 导入再转内部比例；本 Skill 不要写 `0~1` 或百分比。

## 工作流 Checklist

```
- [ ] 解析 SKILL_ROOT；多设备先 devices，之后命令加 --serial
- [ ] tool.py info，把 resolution / dpi / orientation 写入 manifest 与 script
- [ ] tool.py init ./task_bundle --task-name "..."
- [ ] 明确目标与成功判据；已有 bundle 则增量改
- [ ] 读 constraints.md，再按场景路由读 playbook + 对应分册
- [ ] 需要画面：capture 到 ./task_bundle/.capture/screen.png；截图像素与 resolution 不一致时工具会改写 bundle
- [ ] 需要点控件：choose-locator → dump-ui -o ./task_bundle/.capture/nodes.json；用输出里的 clickNodeDraft / 字段原样写入
- [ ] 需要模板：crop 到 images/，把返回的 imagePath 与 searchRegion 写入 clickImage
- [ ] 需要颜色：color 读取 #RRGGBB 再写 clickColor
- [ ] 写/改 script.json；已有节点优先 `patch --id`，不要无故重编号
- [ ] tool.py validate ./task_bundle ；失败则按每条 error 的 hint/doc 修复
- [ ] tool.py pack ./task_bundle -o ./task_bundle.zip
- [ ] 告诉用户：明文 zip 已生成；列出人工复查项（登录、验证码、随机弹窗、找图、节点）。App 导入界面尚未接入
```

## 设备约定

细节以 [tool.md](references/tool.md) 为准。

- 多设备必须 `--serial` 或 `ADB_SERIAL`
- 先 `info`，再写坐标；横竖屏变化后重新 `info` + `capture`
- `dump-ui` 的 depth 根为 **1**
- 包名用 `packages` 或 `current-app`，不要写应用显示名

## 增量修改

用户说「把第 3 步改成点图 / 前 2 步合成一组循环」时：改已有 `script.json`，保留未改节点的 id。优先 `tool.py patch`。详见 edit-existing / group-loop。

## 更多

- 协议：[references/ir-schema.md](references/ir-schema.md)
- 边界：[references/constraints.md](references/constraints.md)
- 分册索引：[references/action-catalog.md](references/action-catalog.md)
- closed：[references/closed-actions.md](references/closed-actions.md)
- 定位选择：[references/playbooks/choose-locator.md](references/playbooks/choose-locator.md)
- Schema：[schemas/ir.schema.json](schemas/ir.schema.json)、[schemas/manifest.schema.json](schemas/manifest.schema.json)
- 样例：[examples/README.md](examples/README.md)
