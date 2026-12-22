# AutoTouch Skill（AI 生成任务包）

给 Cursor / Claude Code 等 Agent 使用的 Skill：连接用户授权的 Android 设备或模拟器，按 **Public Schema** 产出明文 `task_bundle`。App 侧已有独立编译器，可把明文包解析成可运行 Job；导入界面尚未接入。

当前 Skill 版本：**1.3.1**，协议：**1.1**（兼容只含 v1 动作的 `1.0` 包）。本 Skill 交付明文 bundle / zip。

## 安装

将本目录作为 Skill 添加到你的 AI 工具。需要时在对话中 **显式调用** 本 Skill，避免误触 ADB。

| 产品 | 建议 |
|------|------|
| Cursor | 把本仓库放到项目 `.cursor/skills/auto-touch-task-bundle/`，或直接打开本仓后引用 |
| Claude Code | 把本仓库放到项目 skills 目录，确保能读到 `SKILL.md` |
| 其它 Agent | 以 `SKILL.md` 为总控，工作目录指向本仓库根 |

仓库地址：[https://github.com/unknownzhouz/auto-touch-skill](https://github.com/unknownzhouz/auto-touch-skill)

```bash
git clone https://github.com/unknownzhouz/auto-touch-skill.git
```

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
python scripts/tool.py pack ./task_bundle -o ./task_bundle.zip
```

包为**普通 zip、不加密**。

## 前置

- 本机已安装 `adb`，设备已授权调试
- Python 3.10+（`validate` / `pack` / 离线 `init` / `dump-ui` 仅标准库；`crop` / `color` 需要 Pillow）

```bash
pip install -r requirements.txt
python scripts/tool.py devices
python tests/test_validate.py
```

## 文档

| 文件 | 用途 |
|------|------|
| [SKILL.md](SKILL.md) | Agent 总控（必读） |
| [references/ir-schema.md](references/ir-schema.md) | 协议与公共字段 |
| [references/action-catalog.md](references/action-catalog.md) | 动作分册索引 |
| [references/closed-actions.md](references/closed-actions.md) | closed 动作名单 |
| [references/constraints.md](references/constraints.md) | Agent 写入边界与默认值 |
| [references/01-touch-actions.md](references/01-touch-actions.md) 等 | 按场景读对应分册 |
| [references/tool.md](references/tool.md) | 采集 / dump / 校验 / 打包命令 |
| [references/playbooks/choose-locator.md](references/playbooks/choose-locator.md) | 点击定位方式选择 |
| [references/playbooks/](references/playbooks/) | 高频场景短流程 |
| [schemas/](schemas/) | JSON Schema |
| [examples/README.md](examples/README.md) | 样例索引 |
| [CHANGELOG.md](CHANGELOG.md) | 版本说明 |

## 隐私与用途

- 截图可能含聊天、支付等敏感信息，默认仅本地处理；勿把含隐私的 bundle 发到公开渠道。
- 仅用于用户本人授权设备上的自动化。不要用于绕过登录、验证码、支付或未授权操作。
- 生成脚本与截图的版权归用户；使用第三方 App 时请遵守其服务条款。
