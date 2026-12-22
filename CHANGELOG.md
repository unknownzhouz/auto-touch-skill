# Changelog

Skill 版本与 `protocolVersion` 分开记录。当前协议为 `1.1`，仍接受仅含 v1 动作的 `1.0` 包。

## 1.3.1 — 2026-12-21

- `validate` 接入 `schemas/ir.schema.json` 与 `manifest.schema.json`
- 节点动作缺 dump、dump 对不上字段，从 warning 升为 error
- `dump-ui -o` 落盘完整未过滤节点；`--query` 只影响阅读用的匹配结果
- `capture` 在 bundle 内或指定 `--bundle` 时，按截图像素对齐 `manifest` / `script` resolution
- 新增 `patch`：按 id 做 merge / replace / delete / append
- 补 `current-app` 解析与 capture 分辨率对齐的离线单测
- 文案改为：编译器可用，导入 UI 仍未接

## 1.3.0 — 2026-12-21

- SKILL 改为最少文件集路由；点控件先走 `choose-locator`
- 新增 closed 完整名单、when / 找字 / 滚列表 playbook、examples 索引
- 统一 nodeDepth 必填、clickColor 已开放、validate error 口径
- `dump-ui` 输出 `nodeDepth`、`clickNodeDraft`、`scrollRowDraft`
- `capture` 回写截图像素并对照 resolution；新增 `current-app`
- `validate` error 附带 `code` / `hint` / `doc`；缺 dump、节点字段对不上 dump、多余根文件会 warning
- `pack` 只打入 manifest / script / images / files
- 新增示例：click-text、click-color、scroll-row、when-check、http-extract；click-node 对照 dump 摘录

## 1.2.1 — 2026-12-21

- 新增 `references/constraints.md`，给 Agent 写明坐标、时长、次数、连点间隔、区域步长等边界
- `validate` 拦截越界：手势时长上限 60000、连点按下必须小于间隔、`clickArea` 必填步长、震动/循环/重试上限、URL 协议、除零等
- SKILL / pitfalls / 分册补充写入约束提醒

## 1.2.0 — 2026-12-21

- 开放 v2 动作：连续点击、区域点击、多指手势、找字、找色、点击节点、滚动行、网页/小程序、音量、震动、简单 `when`、变量/提取子集、文本组、最小 HTTP、窄脚本
- 协议升到 `1.1`；catalog 拆成 01~05 分册
- 新增 `dump-ui` / `color`；`clickNode` 校验强制包名+类名+深度，以及 id/文字/描述之一
- 新增 playbook：控件点击、文本组、按失败修复
- 新增示例 `click-node`、`data-vars`

## 1.1.0 — 2026-12-21

- 补全 Agent 工作流：`devices` / `info` / `init` / `packages` / `gesture`
- 冻结 v1 动作可选字段（长按、滑动按住、找图重试、输入覆盖、Toast 等待等）
- `validate` 增加字段白名单、坐标越界、id 前缀、manifest/script 分辨率一致性
- 新增 playbook：分组循环、增量修改
- 新增示例 `group-loop-swipe` 与负例测试
- 补充 README 安装说明、LICENSE、隐私与用途边界

## 1.0.0 — 2026-12-16

- 首版 v1 骨架：SKILL、Public Schema、catalog、playbook、validate/pack/capture/crop
- `onSuccess` / `onFail` 统一为 `{ type, target? }` 对象
