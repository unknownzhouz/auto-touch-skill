# AutoTouch Skill（AI 生成任务包）

给 Grok Build / Cursor / Claude Code 等 Agent 使用的 Skill：连接用户授权的 Android 设备或模拟器，按 **Public Schema** 产出明文 `task_bundle`。App 可在 **工具 → 任务包导入** 把 zip 安装成可运行任务。

An Agent Skill for Grok Build, Cursor, Claude Code, and similar tools. It captures an authorized Android device or emulator, writes a plaintext `task_bundle` under the Public Schema, and packs a zip that the AutoTouch App can import from **Tools → Task bundle import**.

当前 Skill 版本：**1.0.0**，协议：**1.1**。本 Skill 交付明文 bundle / zip。

Current skill version: **1.0.0**. Protocol: **1.1**. This skill delivers a plaintext bundle / zip.

仓库地址：[https://github.com/unknownzhouz/auto-touch-skill](https://github.com/unknownzhouz/auto-touch-skill)

## 用户怎么用

1. 把本 Skill 装到 Agent 能发现的目录，见下方「安装」。
2. 用 Agent **打开你自己的工作文件夹**，不要把 Skill 仓库当成日常项目打开。
3. 对话里显式调用：`/auto-touch-skill`。整段生成任务可用 Custom Mode 固定本 Skill。
4. 用平常话说需求，例如：「给微信做每日签到，点到签到成功页就停」。
5. 真机采集时：手机打开目标页、亮屏、授权 USB 调试。Agent 会在当前工作区生成 `./task_bundle/` 和 `./task_bundle.zip`。
6. 在 App 打开 **工具 → 任务包导入**，选择 `task_bundle.zip`。导入后按 Agent 列出的复查项人工看一遍。

更具体的提问示例、离线/真机差异和 token 说明见 [references/usage.md](references/usage.md)。

本 Skill 会跑本地命令并可能访问已授权手机，所以默认需要你显式点名，避免误触 ADB。

## 安装

把整个仓库放到 Skill 目录，目录名用 `auto-touch-skill`，里面要能直接看到 `SKILL.md`。  
`~/.agents/skills/` 同时被 Grok Build Agents Window 和 Terminal UI 读取，优先用这个位置。

```bash
git clone https://github.com/unknownzhouz/auto-touch-skill.git ~/.agents/skills/auto-touch-skill
```

| 产品 | 建议目录 |
|------|----------|
| Grok Build Agents Window | `~/.agents/skills/auto-touch-skill/` 或 `~/.cursor/skills/auto-touch-skill/`；项目级可用 `.agents/skills/`、`.cursor/skills/` |
| Grok Build Terminal UI | `~/.agents/skills/auto-touch-skill/` 或 `~/.grok/skills/auto-touch-skill/` |
| Cursor | `~/.cursor/skills/auto-touch-skill/` 或项目 `.cursor/skills/auto-touch-skill/` |
| Claude Code | 项目 `.claude/skills/auto-touch-skill/` |
| Codex / 其它 Agent | 该产品的 skills 目录，保证能读到 `SKILL.md` 并执行本地命令 |

只在某一个项目里用时，克隆到该项目的 `.agents/skills/auto-touch-skill/`。

### GitHub 导入

Grok Build 不能把单独的 Skill 仓库直接当成 Skill 导入。要从 GitHub 安装，需要仓库带插件市场文件；本仓已提供：

- Agents Window：`.cursor-plugin/marketplace.json`
- Terminal UI：`.grok-plugin/marketplace.json`

Agents Window：Customize → From GitHub Repository，填本仓库地址，再安装 `auto-touch-skill` 插件。  
Terminal UI：

```bash
grok plugin marketplace add unknownzhouz/auto-touch-skill
grok plugin install auto-touch-skill --trust
```

从 GitHub 导入后，确认 `SKILL.md` 里的 `metadata.version` 为 `1.0.0`。本地开发请用上面的克隆目录。

安装完成后新开一轮对话，输入 `/auto-touch-skill`，确认 Skill 出现在 `/` 列表中。

Cloud Agent 默认读不到本机 `~/.agents/skills/`。要用 Cloud Agent，需同步 `~/.cursor/skills/`，或把 Skill 放进项目仓库。Cloud Agent 通常也没有本机 USB，不能做真机采集。

## 环境检查

普通用户跑 `doctor` 即可，不必先跑测试。

```bash
python3 --version
python3 scripts/tool.py doctor
```

需要：

- Python 3.10+。macOS 自带的 `python3` 可能是 3.9，这时改用 `python3.12`
- 真机采集还要 `adb`，以及已授权的手机或模拟器
- `crop` / `color` 需要 Pillow：`pip install -r requirements.txt`
- 可写的用户工作区，用来生成 `./task_bundle/`

`doctor` 会报告 Python、Pillow、adb、设备和离线能力。没有手机时，仍可离线 `init` / `validate` / `pack`。

维护者再跑：

```bash
python3 tests/test_validate.py
```

只有对话、不能跑命令的模型，可以按说明书起草 JSON，但不能完成采集、`validate`、`pack`。

## 产出位置

在用户**当前工作区**写入：

```text
./task_bundle/
├── manifest.json
├── script.json
├── images/
├── files/          # 可选：文本组、脚本
└── .capture/       # 全屏截图 / dump 草稿，不会打进 zip
```

打包：

```bash
python3 "$SKILL_ROOT/scripts/tool.py" pack ./task_bundle -o ./task_bundle.zip
```

包为**普通 zip、不加密**。`.capture/` 可能含屏幕隐私，不要发到公开渠道。

## 文档

| 文件 | 谁读 | 用途 |
|------|------|------|
| [README.md](README.md) | 用户 | 安装、调用、环境 |
| [references/usage.md](references/usage.md) | 用户 | 怎么提问、交付后看什么、token |
| [SKILL.md](SKILL.md) | Agent | 总控，按需加载 |
| [references/tool.md](references/tool.md) | Agent | 命令，禁止改去读 `tool.py` |
| [references/constraints.md](references/constraints.md) | Agent | 写入边界 |
| [references/playbooks/](references/playbooks/) | Agent | 按场景只读一篇 |
| [examples/README.md](examples/README.md) | Agent | 需要对照时只开一个样例 |
| [CHANGELOG.md](CHANGELOG.md) | 维护者 | 版本说明 |

## 隐私与用途

- 截图可能含聊天、支付等敏感信息，默认仅本地处理；勿把含隐私的 bundle 发到公开渠道。
- 仅用于用户本人授权设备上的自动化。不要用于绕过登录、验证码、支付或未授权操作。
- 生成脚本与截图的版权归用户；使用第三方 App 时请遵守其服务条款。
- 本仓只包含公开协议、说明书和采集脚本。App 导入编译在闭源 App 内完成。
