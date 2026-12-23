# AutoTouch Skill（AI 生成任务包）

给 **Grok Build、Cursor、Claude Code、Codex** 用的 Skill：连接你授权的 Android 手机或模拟器，按公开协议生成明文任务包。装进 App 后，在 **工具 → 任务包** 选择 zip，即可得到可运行任务。导出可写到共享文件夹，方便和 Agent 来回改。同一任务导出后再导入时，若本机仍有该任务，会先询问是否覆盖。

An Agent Skill for Grok Build, Cursor, Claude Code, and Codex. It captures an authorized Android device or emulator, writes a plaintext task bundle, and packs a zip the AutoTouch App can import from **Tools → Task bundle import**. Reimporting a bundle whose `taskId` matches an existing job asks before overwriting that job.

当前 Skill 版本：**1.0.0**，协议：**1.1**。仓库：[https://github.com/unknownzhouz/auto-touch-skill](https://github.com/unknownzhouz/auto-touch-skill)

## 三步用起来

1. 安装本 Skill，见下方「安装」。
2. 用 Agent **打开你自己的工作文件夹**。不要把 Skill 仓库当成日常项目打开。
3. 在对话里点名本 Skill，再用平常话说需求，例如：「给微信做每日签到，点到签到成功页就停」。

真机采集时，手机停在目标页、保持亮屏，并授权 USB 调试。做完后 Agent 会在当前工作区留下草稿目录，以及一个按任务名命名的 zip，例如 `微信每日签到.zip`。把这个 zip 拷到手机，在 App 里导入即可。导入后按 Agent 列出的复查项人工看一遍。

本 Skill 会跑本地命令，也可能访问已授权手机，所以请显式点名后再用，避免误触 ADB。

| 产品 | 怎么点名 |
|------|----------|
| Grok Build / Cursor / Claude Code | `/auto-touch-skill` |
| Codex | `$auto-touch-skill`，或先 `/skills` 再选 |

整段生成任务时，也可以用该产品的固定模式钉住本 Skill。

更具体的提问示例、离线/真机差异和 token 说明见 [references/usage.md](references/usage.md)。

## 安装

把整个仓库放到对应产品的 Skill 目录，目录名用 `auto-touch-skill`，里面要能直接看到 `SKILL.md`。

Grok Build、Cursor、Codex 都可以读 `~/.agents/skills/`：

```bash
git clone https://github.com/unknownzhouz/auto-touch-skill.git ~/.agents/skills/auto-touch-skill
```

Claude Code 读 `~/.claude/skills/`。可以单独再装一份，也可以链到上面的目录：

```bash
git clone https://github.com/unknownzhouz/auto-touch-skill.git ~/.claude/skills/auto-touch-skill
# 或：ln -s ~/.agents/skills/auto-touch-skill ~/.claude/skills/auto-touch-skill
```

只在某一个项目里用时：Grok Build / Cursor / Codex 放到该项目的 `.agents/skills/auto-touch-skill/`；Claude Code 放到 `.claude/skills/auto-touch-skill/`。

| 产品 | 建议目录 |
|------|----------|
| Grok Build Agents Window | `~/.agents/skills/auto-touch-skill/` 或 `~/.cursor/skills/auto-touch-skill/`；项目级可用 `.agents/skills/`、`.cursor/skills/` |
| Grok Build Terminal UI | `~/.agents/skills/auto-touch-skill/` 或 `~/.grok/skills/auto-touch-skill/` |
| Cursor | `~/.agents/skills/auto-touch-skill/` 或 `~/.cursor/skills/auto-touch-skill/`；项目级可用 `.agents/skills/`、`.cursor/skills/` |
| Claude Code | `~/.claude/skills/auto-touch-skill/` 或项目 `.claude/skills/auto-touch-skill/` |
| Codex | `~/.agents/skills/auto-touch-skill/` 或项目 `.agents/skills/auto-touch-skill/` |

Codex 旧目录 `~/.codex/skills/` 仍可能被读取，新安装请用 `~/.agents/skills/`。

### 从 GitHub 导入

Grok Build 不能把单独的 Skill 仓库直接当成 Skill 导入。要从 GitHub 安装，需要仓库带插件市场文件；本仓已提供：

- Agents Window：`.cursor-plugin/marketplace.json`
- Terminal UI：`.grok-plugin/marketplace.json`

Agents Window：Customize → From GitHub Repository，填本仓库地址，再安装 `auto-touch-skill` 插件。  
Terminal UI：

```bash
grok plugin marketplace add unknownzhouz/auto-touch-skill
grok plugin install auto-touch-skill --trust
```

Cursor / Claude Code / Codex 用上面的克隆目录即可。Codex 也可以用 `$skill-installer`，让它从本仓库拉取。

从 GitHub 导入后，确认 `SKILL.md` 里的 `metadata.version` 为 `1.0.0`。本地开发请用克隆目录。

安装完成后新开一轮对话，按上表点名，确认本 Skill 能被选中。

Cloud Agent 默认读不到本机 `~/.agents/skills/`。要用 Cloud Agent，需同步该产品能读到的用户目录，或把 Skill 放进项目仓库。Cloud Agent 通常也没有本机 USB，不能做真机采集。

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
- 可写的用户工作区，用来生成草稿目录和 zip

`doctor` 会报告 Python、Pillow、adb、设备和离线能力。没有手机时，仍可离线 `init` / `validate` / `pack`。

维护者再跑：

```bash
python3 tests/test_validate.py
```

只有对话、不能跑命令的模型，可以按说明书起草 JSON，但不能完成采集、`validate`、`pack`。

## 产出位置

生成过程默认写在用户**当前工作区**的 `./task_bundle/`，方便 Agent 改同一份草稿：

```text
./task_bundle/
├── manifest.json
├── script.json
├── images/
├── files/          # 可选：文本组、脚本
└── .capture/       # 全屏截图 / dump 草稿，不会打进 zip
```

交付给 App 的是 zip。App 认的是 zip 里的 `manifest.json` 和 `script.json`，文件名可以按任务命名：

```bash
python3 "$SKILL_ROOT/scripts/tool.py" pack ./task_bundle
```

不写 `-o` 时，会在草稿目录旁边生成 `<任务名>.zip`，例如 `./微信每日签到.zip`。需要固定路径时再写 `-o ./某个名字.zip`。

包为**普通 zip、不加密**。`.capture/` 可能含屏幕隐私，不要发到公开渠道。工作区里可以同时留下多份不同任务名的 zip；后一次同名打包会覆盖同名文件。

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
