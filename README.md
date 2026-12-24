**简体中文** · [English](README.en.md)

# AutoTouch Skill（AI 生成任务包）

这是给 **Grok Build、Cursor、Claude Code、Codex** 使用的 Agent Skill。Agent 在电脑上通过 adb 采集你授权的 Android 手机或模拟器当前页，按公开协议写出任务包，并打成 zip。配套 Android 应用是 **自动按键点击**，下文简称 **App**。

本 Skill **只负责在电脑上生成任务包**。zip 需要你传到手机，在 App 里导入后才会变成可运行任务。任务在手机上的点击、输入由 App 执行。你在 App 里改过任务后，可以再导出 zip，交回电脑上的 Agent 继续改。

当前 Skill 版本：**1.0.0**，协议：**1.1**。仓库：[https://github.com/unknownzhouz/auto-touch-skill](https://github.com/unknownzhouz/auto-touch-skill)。许可：[MIT](LICENSE)。

## 目录

- [这是什么](#这是什么)
- [快速开始](#快速开始)
- [开始前准备](#开始前准备)
- [完整使用过程](#完整使用过程)
- [和 App 来回改](#和-app-来回改)
- [怎么说需求](#怎么说需求)
- [真机、离线、Cloud](#真机离线cloud)
- [安装](#安装)
- [环境检查](#环境检查)
- [你会拿到什么](#你会拿到什么)
- [复查与 Token](#复查与-token)
- [常见问题](#常见问题)
- [隐私与用途](#隐私与用途)
- [文档](#文档)
- [许可](#许可)

## 这是什么

本 Skill 把「让手机自动完成某件事」写成 App 能导入、能运行的任务包。

它可以：

- 在电脑上连接你授权的 Android 手机或模拟器，采集当前页的截图和控件信息
- 按公开协议写出任务包，校验后打成 zip
- 在你把 zip 传到手机后，由你在 App 底部 **工具 → 任务包** 导入，得到可运行任务
- 读取 App 导出的任务包 zip，按你的新要求修改，再打出新的 zip

使用前需要：

1. 把本 Skill 装进你正在用的电脑端 Agent
2. 在手机上安装 **自动按键点击**

本仓库只包含公开协议、说明书和采集脚本，不包含 App。生成在电脑上完成；导入和运行在手机上完成。采集对象是计算器、设置等**目标应用**的当前页，不是自动按键点击自己的界面。

请只在本人设备或已获授权的设备上使用。登录、验证码、支付确认、系统权限弹窗需要你自己完成。

## 快速开始

1. 按下方 [安装](#安装) 装好本 Skill。
2. 在 Agent 中打开你用来存放任务草稿的工作文件夹，不要打开 Skill 安装目录。
3. 在对话中指定本 Skill，再用日常语言说明任务。

本 Skill 会在电脑上执行命令，并可能通过 adb 访问已连接设备。请先在对话中指定本 Skill，再让 Agent 开始做任务。

| 产品 | 怎么指定 |
|------|----------|
| Grok Build / Cursor / Claude Code | `/auto-touch-skill` |
| Codex | `$auto-touch-skill`，或先 `/skills` 再选择 |

装好并打开工作区后，可以把下面这段话发给 Agent：

```text
请使用 auto-touch-skill。先检查本机环境。然后做这个任务：打开计算器，计算 12+34。做完后告诉我电脑上 zip 的完整路径，以及导入 App 后需要我复查的项。
```

需要真机采集时：把手机或模拟器连到电脑，打开计算器并停在主界面，保持亮屏。生成完成后，把电脑上的 zip 传到手机，在 App 里导入，再按 Agent 列出的项目复查。

## 开始前准备

**在电脑上生成任务包**

- Python 3.10 或更高版本
- 一个可写的工作文件夹，用作 Agent 工作区（草稿写在 `./task_bundle/`，zip 也写在这里）
- 需要裁剪找图模板或取色时：在 Skill 目录执行 `pip install -r requirements.txt`，安装 Pillow
- 真机采集：已安装 `adb`；手机或模拟器已连接，并完成 USB 调试授权；设备停在目标应用页面，屏幕保持点亮

**在手机上导入并运行**

- 已安装自动按键点击
- 按 App 提示开启运行任务所需的权限
- 若目标应用需要登录，先完成登录；运行前停在任务开始页

没有连接设备时，仍可根据已有材料起草、修改、校验和打包。新的截图、控件信息和分辨率需要连接设备采集，或由你提供截图和控件导出文件。

## 完整使用过程

下面用「打开计算器，计算 12+34」走一遍。其他任务的步骤相同。

1. **说清需求。** 说明要操作哪个应用、从哪一页开始、要做什么、怎样算成功。例如：「计算器，从主界面开始，依次输入 12+34 并得出结果。」先打开计算器，停在主界面。
2. **让 Agent 生成任务包。** 指定本 Skill 后，Agent 会检查环境、采集当前页，把草稿写到工作区的 `./task_bundle/`，再校验并打包。这一步只在电脑上生成文件，不会在手机上自动点计算器。
3. **拿到 zip。** zip 默认写在电脑工作区，文件名与任务名相同，例如 `./计算器计算12加34.zip`。
4. **传到手机并导入。** 把 zip 拷到手机后，打开自动按键点击，进入底部 **工具 → 任务包**，点 **选择任务包**，选 **从手机中选择**，选中这个 zip 并导入。
5. **运行前复查。** 导入成功后打开该任务，按 App 提示开启权限，再按 [复查与 Token](#复查与-token) 检查后运行。运行后计算器应显示 `46`。

## 和 App 来回改

任务包页可以导入，也可以导出。你可以先让 Agent 生成，再在 App 里修改，然后把导出的 zip 交回 Agent 继续改。

**导入**

1. 打开底部 **工具 → 任务包**
2. 点 **选择任务包**
3. 选 **从手机中选择**，或选 **从共享文件夹导入**

**导出**

1. 点 **导出 Agent**
2. 选择要导出的任务
3. 选 **导出到其他文件夹**，或选 **导出到共享文件夹**

共享文件夹在手机存储里。自动按键点击的默认路径是 `/sdcard/自动按键点击Agent任务包/`。若你改过路径，以任务包页显示的路径为准。首次使用共享文件夹需要存储权限。电脑上的 zip 和这个目录不会自动同步：导出后把 zip 交回电脑，让 Agent 修改，再把新 zip 传到手机导入。

导入规则：

- 任务包里的 `taskId` 为 `0` 时，导入会新建一条任务；即使任务名相同，也会再新建一条
- App 导出时会把本机任务 id 写进 `taskId`
- 在同一台手机上再次导入时，若 `taskId` 不是 `0`，且本机仍有这条任务，App 会询问覆盖原任务，或另存为新任务；是否对应原任务看任务 id，不看任务名
- 覆盖时，其它任务也在用的文本组不会被改动；全局文本/数值变量只更新名称和默认值，运行中的当前值不变
- 让 Agent 改已有任务时，请把导出的 zip 交给它，不要另起一份无关草稿

换机、改分辨率或目标应用改版后，请重新核对找图模板和点击位置。

## 怎么说需求

尽量一次说清这 4 件事：

| 要说清 | 例子 |
|--------|------|
| 要操作哪个应用 | 计算器 |
| 从哪一页开始 | 计算器主界面 |
| 要做什么 | 依次输入 12+34 |
| 怎样算成功 | 屏幕显示 46 |

可以直接这样说：

- 「用 auto-touch-skill，打开计算器，计算 12+34。」
- 「把第 3 步改成点击数字 5，其它步骤别动。」
- 「没有手机，先按 1080x2400 起草，我晚点再采集。」
- 「校验这个任务包，有错就修。」
- 「我已经把 App 导出的 zip 拷到电脑上了，按我刚才的修改继续改。」

同一工作区做第二个任务时，告诉 Agent 换一个任务名。

下面这些需要你自己处理：目标应用登录、验证码、支付确认、系统权限弹窗、目标应用改版后的界面变化。

## 真机、离线、Cloud

| 场景 | 能做什么 | 需要你自己处理的 |
|------|----------|------------------|
| 本机 Agent + 已连接设备 | 采集、生成、校验、打包 | 登录、验证码、支付确认 |
| 本机 Agent、无设备 | 按已有材料起草、改稿、校验、打包 | 新的截图、控件导出文件、分辨率 |
| Cloud Agent / 远程会话 | 一般只能改稿和校验 | 本机设备，以及本机上的 Skill 目录 |

多台设备同时连着时，告诉 Agent 用哪一台。Cloud Agent 一般读不到你电脑上的 Skill 目录，也访问不到你电脑上的 adb 设备。真机采集请改在已连接设备的本机 Agent 上做。

## 安装

安装本 Skill 与打开工作文件夹是两件事。Skill 装进 Agent 能发现的位置；生成任务时打开你自己的工作文件夹。

优先用产品自带的导入。本仓库已包含插件市场文件，Grok Build 和 Cursor 可以从 GitHub 安装。

**Grok Build / Cursor（Agents 窗口）**

Customize → From GitHub Repository，填入 `https://github.com/unknownzhouz/auto-touch-skill`，再安装 `auto-touch-skill`。

**Grok Build Terminal UI**

```bash
grok plugin marketplace add unknownzhouz/auto-touch-skill
grok plugin install auto-touch-skill --trust
```

没有导入入口，或导入失败时，把整个仓库克隆到该产品的用户级 Skill 目录。目录名用 `auto-touch-skill`，打开后应能直接看到 `SKILL.md`。

Grok Build、Cursor、Codex：

```bash
git clone https://github.com/unknownzhouz/auto-touch-skill.git ~/.agents/skills/auto-touch-skill
```

Claude Code：

```bash
git clone https://github.com/unknownzhouz/auto-touch-skill.git ~/.claude/skills/auto-touch-skill
```

| 产品 | 用户级目录 |
|------|------------|
| Grok Build Agents Window | `~/.agents/skills/auto-touch-skill/` 或 `~/.cursor/skills/auto-touch-skill/` |
| Grok Build Terminal UI | `~/.agents/skills/auto-touch-skill/` 或 `~/.grok/skills/auto-touch-skill/` |
| Cursor | `~/.agents/skills/auto-touch-skill/` 或 `~/.cursor/skills/auto-touch-skill/` |
| Claude Code | `~/.claude/skills/auto-touch-skill/` |
| Codex | `~/.agents/skills/auto-touch-skill/` |

只有需要把本 Skill 固定在某一个仓库里时，才放到该项目的 Skill 目录：Grok Build / Cursor / Codex 用 `.agents/skills/auto-touch-skill/`，Claude Code 用 `.claude/skills/auto-touch-skill/`。

安装完成后新开一轮对话，确认本 Skill 能被选中。

## 环境检查

前提见 [开始前准备](#开始前准备)。让 Agent 执行 `doctor` 即可。若要自己跑，把路径换成实际安装位置，例如：

```bash
python3 ~/.agents/skills/auto-touch-skill/scripts/tool.py doctor
```

按检查结果安装缺失项。只能对话、不能执行命令的模型，无法完成采集、校验和打包。

## 你会拿到什么

生成过程默认写在当前工作区的 `./task_bundle/`：

```text
./task_bundle/
├── manifest.json
├── script.json
├── images/
├── files/          # 可选：文本组、脚本
└── .capture/       # 全屏截图和控件导出，不会打进 zip
```

交给 App 导入的是 zip，不是这个草稿目录。默认文件名与任务名相同，例如 `./计算器计算12加34.zip`。这个文件在电脑上，需要你再传到手机。

任务包是普通 zip，不加密。`.capture/` 可能含屏幕内容，不要发到公开渠道。

生成完成后，Agent 应告诉你：做了什么、zip 的完整路径、校验是否通过、导入后需要你人工复查的项。

## 复查与 Token

导入后、正式运行前，请人工看一遍：

- 运行所需权限是否已按 App 提示开启
- 若目标应用需要登录，是否已登录；当前页是否就是任务开始页
- 找图模板是否容易受换肤影响
- 节点文字是否会随账号或语言变化
- 是否可能遇到随机弹窗、权限框
- 任务是否可能误触支付、分享、删除
- 换机、改分辨率或页面改版后，找图和点击位置是否仍正确

调用本 Skill 会消耗模型 token。下面这些做法会增加消耗，也更容易把屏幕内容带进对话：

- 把 Skill 仓库当作工作区
- 让 Agent 不带关键词读取整页控件
- 让 Agent 把完整控件树或反复截图读进对话

截图和控件导出默认留在本地 `.capture/`，不会打进 zip。

## 常见问题

| 现象 | 你可以先做的 |
|------|----------------|
| 对话里选不到本 Skill | 确认已导入或已放到 Skill 目录，且其中有 `SKILL.md`，然后新开对话 |
| Python 版本不够 | 安装 Python 3.10 或更高版本 |
| `adb not found` | 安装 Android platform-tools，并保证 `adb` 在 PATH 中 |
| 手机未出现或未授权 | 打开 USB 调试，在手机上点允许 |
| 多台设备 | 告诉 Agent 用哪一台 |
| 读不到控件 | 让 Agent 改用找字或找图 |
| Cloud Agent 找不到手机 | 改在已连接设备的本机 Agent 上采集 |
| 手机上看不到刚生成的 zip | 先把电脑上的 zip 传到手机，再导入 |
| 导入后任务无法运行 | 按 App 提示开启权限；若目标应用需要登录，确认已登录并停在开始页 |
| 导入后表现和采集时不同 | 核对该应用是否仍停在开始页、页面是否改版、分辨率是否变化 |
| 导出后想让 Agent 继续改 | 把导出的 zip 交回电脑工作区，再让 Agent 打开这份包 |

## 隐私与用途

- 截图可能含聊天、支付等敏感信息，默认只在本地处理；不要把含隐私的任务包发到公开渠道。
- 仅用于你本人授权设备上的自动化。不要用于绕过登录、验证码、支付，或未授权操作。
- 生成的脚本与截图归你所有；使用第三方应用时请遵守其服务条款。
- 本仓库只包含公开协议、说明书和采集脚本。导入和运行在 App 内完成。

## 文档

日常使用阅读本页即可。Agent 执行任务时会按 [SKILL.md](SKILL.md) 加载所需说明。

## 许可

本仓库采用 [MIT 许可](LICENSE)。