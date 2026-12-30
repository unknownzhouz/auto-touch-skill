---
name: auto-touch-skill
description: >-
  根据用户授权的 Android 设备采集，生成「自动按键点击」任务包 zip，并完成校验与打包。
  Generates an importable 自动按键点击 job zip from authorized Android device
  capture via ADB, then validates and packs it. Use when the user explicitly
  asks to create or edit 自动按键点击 automation jobs, click-image templates,
  click-node or click-text flows, drag-and-drop, groups/loops, text groups,
  Excel or email steps, in-job AI, or pack a job zip.
  Users copy the zip to the phone, then import it in the App under 工具 → 任务包.
  The same page can export a zip for later Agent edits. Zip filename may follow
  the job name. Shared-folder export writes to a fixed phone directory. If the
  phone is still connected, the Agent can fetch or place the zip by that path;
  otherwise the user copies the file.
  The Skill itself only writes the job zip on the computer. An `ai` step inside
  the job runs later in the App, after import.
license: MIT
compatibility: >-
  Needs a local shell, Python 3.10+, and file read/write. Device capture also
  needs adb. Offline init/validate/pack works without a phone. Works in Grok
  Build, Cursor, Claude Code, Codex, and other agents that can load SKILL.md
  and run commands.
metadata:
  version: "1.1.0"
disable-model-invocation: true
---

# 自动按键点击 Skill

按公开协议写出任务包。禁止 Fastjson `@type`、加密分享包、内部 Long id。  
`SKILL_ROOT` = 含本 `SKILL.md` 的目录。命令一律：

```bash
python3 "$SKILL_ROOT/scripts/tool.py" <command>
```

`python3 --version` 须为 3.10+，不足则换本机已安装的 3.10+ 解释器。  
`--serial` / `ADB_SERIAL` 放在子命令**前面**：`python3 "$SKILL_ROOT/scripts/tool.py" --serial <id> dump-ui --query "登录"`。  

草稿写到**用户当前工作区** `./task_bundle/`；不要把 Skill 安装目录当用户项目。`pack` 默认写出 `<taskName>.zip`（例如 `./计算器计算12加34.zip`）；用户指定了文件名就用用户的。

本 Skill 只在电脑上生成任务包，不在手机上执行任务。交付时告诉用户 zip 在电脑上的完整路径，并说明需要先传到手机，再在 App 底部 **工具 → 任务包** 导入。共享文件夹以任务包页显示的路径为准；自动按键点击的默认路径是 `/sdcard/自动按键点击Agent任务包/`。设备仍连着电脑时，可用 adb 按该路径取回或放回 zip；已经断开时，请用户把 zip 拷回电脑工作区。对用户说明导入结果时不要提 `taskId`：第一次导入会新建任务；再次导入 App 导出的包且本机还有原来那条任务时，会询问覆盖原任务，或另存为新任务。改导出包时保留 `taskId`，以及步骤、变量、文本组的原有 id。导入后提醒用户人工复查权限、启动类型、登录（如需要）、找图与节点。

## Token 纪律

本 Skill 按需加载。违反下面规则会明显增加 token，也会把隐私截图和完整控件树带进对话。

1. 只读本页路由和当前阶段需要的文件。不要一次读完全部 `references/`、playbook、examples。
2. 禁止阅读 `scripts/tool.py`、`scripts/schema_check.py`、`schemas/*.json`、`CHANGELOG.md`。命令说明以 [tool.md](references/tool.md) 为准，校验以 `validate` 输出为准。
3. 禁止把完整 `.capture/nodes.json`、uiautomator XML、截图像素、整个 `script.json` 贴进对话。控件字段用 `dump-ui --query` 的 stdout。
4. 截图只保存到 `.capture/screen.png`。需要看图时直接查看该文件，不要反复 `capture`，也不要把图片转成文字描述长文。
5. 按阶段打开说明文件：
   - 采集： [tool.md](references/tool.md)；点控件再加 [choose-locator.md](references/playbooks/choose-locator.md)
   - 写脚本： [constraints.md](references/constraints.md) + 当前动作分册
   - 变量 / 文本组：再读 [05-variables.md](references/05-variables.md)
   - 提取 / HTTP / 脚本 / `variable` 动作：再读 [05-data-file.md](references/05-data-file.md)
   - 拖拽 / 合成拖拽：再读 [06-slide.md](references/06-slide.md)
   - 分流 / 全局监听 / 倒计时 / 等通知：再读 [07-flow.md](references/07-flow.md)
   - 运行前弹窗或让用户填变量：再读 [08-dialog.md](references/08-dialog.md)
   - Excel / 分享文件 / 邮件：再读 [09-files.md](references/09-files.md)
   - 任务里看图问答或调用大模型：再读 [10-ai.md](references/10-ai.md)
   - 手势组：再读 [01-touch-actions.md](references/01-touch-actions.md) 的 gestureGroup 节
   - 特征点图：再读 [02-vision-actions.md](references/02-vision-actions.md) 的 clickFeature 节
   - 提示音 / 朗读：再读 [03-app-input.md](references/03-app-input.md) 的 playSound 节
   - `validate` 失败：按 error 的 `hint` / `doc` 回读对应页。`APP_VALUE` warning 不是失败
6. 对用户只汇报：做了什么、产出路径、是否通过校验、需要人工复查的项。

## 硬规则

1. 只写 bundle 内的 `manifest.json` + `script.json` + `images/` + 可选 `files/`。全屏截图和 dump 放 `.capture/`。
2. 字段英文 lowerCamelCase。`onSuccess` / `onFail` 必须是对象。
3. 未开放的 `actionType` 拒绝生成。完整 closed 名单见 [closed-actions.md](references/closed-actions.md)。
4. 写入 `script.json` 前读 [constraints.md](references/constraints.md)。边界以该页为准。
5. 改完必须 `validate`；有 error 按报错里的 `hint` / `doc` 修，再 `validate`，通过后才 `pack`。App 导出包（`taskId > 0`）里的 `APP_VALUE` warning 是用户原值，没点名的步骤不要改。
6. 仅操作用户授权设备。拒绝验证码绕过、支付、盗号、未授权自动化。
7. 点控件、拖拽的起点和终点，都先走 [choose-locator.md](references/playbooks/choose-locator.md)。`clickNode` / `scrollRow` / `extract.mode=node` / 节点条件 / 点对象 `type: node` 必须先 `dump-ui --query`，字段从匹配节点抄；`depth` 写入 `nodeDepth`。`extract.mode=node` 建议带稳定 `nodeId`。
8. 先 `doctor`。缺目标 App、成功标准或当前页时，用一条短消息问清，再采集。
9. OCR 路径建议显式写 `ocrMode`，省略按原生默认 `A`。节点文字不要写。
10. 变量默认关联当前任务。用户明确要求全局变量时，才写 `"scope": "global"`。
11. 新建变量必须按用途选类型。延时、循环、序号、滚动行只能建整数 `number`。
12. 结构绑定用 `var_*`；字符串插值用 `@{变量名}`。同一字段若有固定 / 随机 / 变量多种类型，只写一种。
13. 用户没指定的 App 默认值必须写入 `script.json`，例如找图 `threshold: 0.85`。完整表见 [constraints.md](references/constraints.md)。`pack` 也会补齐漏写项。
14. 按任务起点选择 `launchType`：先打开应用或从桌面开始用 `homeFirst`，从当前界面开始用 `immediate`。规则见 [constraints.md](references/constraints.md)。改导出包时保留原值，除非用户要求改。交付时告诉用户 App 里对应的是「从Home启动」还是「自行选择」。

## 场景路由（先匹配意图，再读最少文件）

| 用户意图 | 必读 | 不要读 |
|----------|------|--------|
| 截区域 / 做点击图片模板 | [crop-click-image.md](references/playbooks/crop-click-image.md) | 03~05 与其它动作分册 |
| 点按钮 / 控件 / 文字 / 图标 / 坐标 | [choose-locator.md](references/playbooks/choose-locator.md) → 选中动作的分册节 | 未选中的分册 |
| 图标会缩放或轻微变形 | [choose-locator.md](references/playbooks/choose-locator.md) → [02-vision-actions.md](references/02-vision-actions.md) 的 clickFeature 节 | 06 以后的分册 |
| 打开 App、签到、当前页关一次弹窗、滑一下 | [simple-checkin.md](references/playbooks/simple-checkin.md) → [choose-locator.md](references/playbooks/choose-locator.md) → 选中动作的分册节 | 变量页与数据动作页 |
| 把 A 拖到 B / 合成两个相同目标 | [choose-locator.md](references/playbooks/choose-locator.md) → [06-slide.md](references/06-slide.md) | 把拖拽写成 `swipe`，除非用户只要两个固定坐标滑动 |
| 打开页面并输入文字 | [form-input.md](references/playbooks/form-input.md) → [03-app-input.md](references/03-app-input.md) | 找图深页，除非定位页要求切图 |
| 运行前弹窗提示，或让用户填变量 | [08-dialog.md](references/08-dialog.md) + [05-variables.md](references/05-variables.md) | 页面输入 playbook |
| 打开网页 / 小程序 / 音量 / 震动 / 按键 / Toast / 关闭 App / 提示音 / 朗读 | [03-app-input.md](references/03-app-input.md) 或 [01-touch-actions.md](references/01-touch-actions.md) 对应节 | 变量页、数据动作页与找图深页 |
| 手势组 / 随机点几下 | [01-touch-actions.md](references/01-touch-actions.md) 的 gestureGroup 节 | 其它分册 |
| 列表滚到某一项 | [scroll-list.md](references/playbooks/scroll-list.md) | 04 以外的结构说明 |
| 看到某图/字/色再执行 | [04-structure.md](references/04-structure.md) | 06 以后的分册，除非同时要分流或全局监听 |
| 按画面走不同分支 | [07-flow.md](references/07-flow.md) 的 multiJump 节 + [04-structure.md](references/04-structure.md) | 触控全集 |
| 任务运行中反复关弹窗 / 处理掉线 | [07-flow.md](references/07-flow.md) 的 globalMonitor 节 | 只关一次弹窗的签到 playbook |
| 等到某个时刻 / 等通知或验证码 | [07-flow.md](references/07-flow.md) 对应节 | 触控全集 |
| 合并前 N 步为分组并循环，次数用固定、随机或变量 | [group-loop.md](references/playbooks/group-loop.md) | 其它 playbook |
| 多条话术 / 变量绑定 | [05-variables.md](references/05-variables.md) | 触控全集 |
| 提取 / HTTP / 脚本 / 改变量 | [05-data-file.md](references/05-data-file.md) | 触控全集 |
| 读/写 Excel、分享文件、发邮件 | [09-files.md](references/09-files.md) | 触控全集 |
| 任务里看图问答、让大模型回答或操作屏幕 | [10-ai.md](references/10-ai.md) + [05-variables.md](references/05-variables.md) | 触控全集 |
| 按失败现象改脚本 | [fix-from-log.md](references/playbooks/fix-from-log.md) | 无现场时不要整份重写 |
| 修改已有 `script.json` | [edit-existing.md](references/playbooks/edit-existing.md) | 不要无故重编号 |
| 任意生成任务 | 先匹配上表场景。对不上时再读 [ir-schema.md](references/ir-schema.md) + [action-catalog.md](references/action-catalog.md)，跳到对应分册 | 全部 playbook |
| 工具命令 / 环境失败 | [tool.md](references/tool.md) | `scripts/tool.py` 源码 |
| 用户问安装、调用、交付物 | [usage.md](references/usage.md) | 动作分册与协议页 |
| 结构坑 | [pitfalls.md](references/pitfalls.md) | 边界数字以 constraints 为准 |
| 样例 | [examples/README.md](examples/README.md) 里与当前意图对应的一个目录 | 不要照抄示例里的估测坐标或 depth |

字段缺了再打开对应分册，不要顺着页眉把相关页全部读完。

## 开放枚举

**结构**：`group`，`empty`，节点公共字段 `when`（图/文/色/节点；`match` 可写 `all` / `any` / `expr` 公式）

**动作**：`click` `swipe` `gesture` `inputText` `openApp` `closeApp` `key` `toast` `clickImage` `clickContinue` `clickArea` `clickAreaRandom` `gestureMulti` `clickText` `clickColor` `clickNode` `scrollRow` `openWeb` `openWeMiniApp` `volume` `vibrate` `variable` `extract` `http` `script` `slide` `mergeSlide` `clickFeature` `gestureGroup` `multiJump` `globalMonitor` `countdown` `listenNotify` `dialogTip` `excelRead` `excelWrite` `email` `shareFile` `playSound` `ai`

其余一律 closed。名单：[closed-actions.md](references/closed-actions.md)。分册索引：[action-catalog.md](references/action-catalog.md)。字段以对应分册为准。

协议固定 `"protocolVersion": "1.1"`。manifest 与 script 都必须写，且保持一致。
新建包 `taskId` 写 `0`。从 App 导出的包会带回本机任务 id，改稿时原样保留。

坐标是采集分辨率下的**像素**，必须带 `resolution`。后续 App 导入再转内部比例；本 Skill 不要写 `0~1` 或百分比。

## 工作流 Checklist

```
- [ ] 解析 SKILL_ROOT；运行 doctor。Python < 3.10 先换解释器
- [ ] 采集任务：doctor 显示 deviceReady 后再 devices / info。多设备时后续命令加 --serial
- [ ] 离线改稿 / 校验 / 打包：可以没有手机，init 时给 --width --height
- [ ] 目标 App、要停在哪一页、成功标准不清楚时，先问用户一句
- [ ] tool.py init ./task_bundle --task-name "..."
- [ ] 采集阶段读 tool.md；需要点控件时再读 choose-locator，只用 dump stdout
- [ ] 写脚本前读 constraints.md，并按场景路由读 playbook 与当前分册
- [ ] 用到变量或文本组时再读 05-variables.md
- [ ] 用到提取 / HTTP / 脚本 / variable 动作时再读 05-data-file.md
- [ ] 用到拖拽时再读 06-slide.md；分流 / 监听 / 倒计时 / 等通知再读 07-flow.md
- [ ] 用到运行前弹窗时再读 08-dialog.md；Excel / 分享 / 邮件再读 09-files.md；任务里的大模型再读 10-ai.md
- [ ] 写/改 script.json；已有节点优先 patch --id，不要无故重编号
- [ ] tool.py validate ./task_bundle ；失败则按每条 error 的 hint/doc 修复。导出包里的 APP_VALUE warning 不要为了消掉去改没点名的步骤
- [ ] tool.py pack ./task_bundle ；默认写出 `<taskName>.zip`。用户指定了 zip 名时再加 `-o`
- [ ] 告诉用户：zip 已生成及电脑上的完整路径，需先传到手机，再在 App 底部「工具 → 任务包」导入；本 Skill 不会在手机上执行任务。说明启动类型是「从Home启动」还是「自行选择」。列出人工复查项（运行权限、启动类型、登录如需要、验证码、随机弹窗、找图、节点）
```

Cloud Agent、远程 SSH 会话通常接不到本机 USB。没有 adb 设备时只做离线起草、`validate`、`pack`，并明确告诉用户采集要在已连手机的本机 Agent 上做。

命令、多设备和 dump 约定见 [tool.md](references/tool.md)。

## 增量修改

用户说「把第 3 步改成点图 / 前 2 步合成一组循环」时：改已有 `script.json`，保留未改节点的 id。优先 `tool.py patch`。详见 edit-existing / group-loop。
