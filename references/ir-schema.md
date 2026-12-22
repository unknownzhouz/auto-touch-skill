# Public Schema（协议）

`protocolVersion` 固定为 **`"1.1"`**。manifest 与 script 都必须写，且保持一致。  
Skill 版本见 `CHANGELOG.md`。交付：明文目录或普通 zip（无 AES）。草稿目录默认叫 `task_bundle/`，zip 文件名可以按任务命名。包内根目录固定为：

```text
manifest.json
script.json
images/          # png 模板
files/           # 可选；文本组、脚本等
```

禁止：`@type`、根目录散落 png、名为 `job` 的加密元数据文件。  
全屏截图和 dump 结果放到 `.capture/`，不要放进 `images/`。

## manifest.json

```json
{
  "protocolVersion": "1.1",
  "skillVersion": "1.0.0",
  "createdAt": "2026-03-26T12:00:00Z",
  "generator": "auto-touch-skill",
  "device": { "serial": "emulator-5554", "model": "Pixel" },
  "resolution": { "width": 1080, "height": 2400 },
  "dpi": 480,
  "orientation": "portrait"
}
```

`resolution` / `dpi` 以采集设备为准。宽高 `1 ~ 20000`。`script.json` 内应重复写 `resolution` 与 `protocolVersion`，且与 manifest 一致。

## script.json 顶层

| 字段 | 类型 | 说明 |
|------|------|------|
| `protocolVersion` | string | 固定 `"1.1"` |
| `taskName` | string | 任务名（可中文）；不能包含 `/` 或 `\` |
| `description` | string | 可选 |
| `launchType` | string | `immediate`（当前界面启动）\| `homeFirst`（先回桌面） |
| `resolution` | object | 必填；`{ width, height }` 像素，须与 manifest 一致 |
| `dpi` | number | 可选 |
| `variables` | array | 可选；`{ id: var_*, type, name?, scope? }`。`type` 为 `text` `number` `position` `area` `picture` `textArray` `numberArray` `time` `timeNow`。按用途选类型，见 [05-data-file.md](05-data-file.md)。`scope` 省略为 `job`；仅用户明确要求时写 `global`。字符串插值写 `@{name}` |
| `textGroups` | array | 可选；`{ id: tg_*, file: files/..., name? }` |
| `items` | array | 顶层节点列表 |

未知顶层字段会被 validate 拒绝。  
OCR 路径必须显式写 `ocrMode`，见 [constraints.md](constraints.md)。

## 节点公共字段

| 字段 | 说明 |
|------|------|
| `itemType` | 顶层必填：`action` \| `group`。组内子节点默认为 action，可省略 `itemType` |
| `id` | 全局唯一。动作 `act_*`，分组 `grp_*`（推荐语义 slug） |
| `name` | 显示名，可中文 |
| `delayMs` | 执行**前**等待。三种写法只选一种：固定 number、随机 `[min,max]`、或整数 number 变量 `"var_*"` |
| `loop` | 三种写法只选一种：`{ "count": n }`、`{ "min": a, "max": b }`、或 `{ "varId": "var_*" }`。变量必须是整数 number |
| `onSuccess` / `onFail` | **对象**，见下「成功/失败流」 |
| `actionType` | 仅 action；见 action-catalog |
| `actions` | 仅 group：子动作数组 |
| `enabled` | 可选，默认 true |
| `when` | 可选，简单条件；失败则该节点失败。见 [04-structure.md](04-structure.md) |

顶层列表字段名必须是 `items`；组内必须是 `actions`。组内 **禁止再套 group**。

## 分组与循环

```json
{
  "itemType": "group",
  "id": "grp_1",
  "name": "分组1",
  "loop": { "count": 5 },
  "actions": [
    { "id": "act_a", "actionType": "click", "x": 100, "y": 200 },
    { "id": "act_b", "actionType": "swipe", "startX": 540, "startY": 1600, "endX": 540, "endY": 500, "duration": 400 }
  ]
}
```

- 用户未起名 → `分组1`、`分组2`…
- 合并前 N 步：按当前 `items` 顺序取出前 N 个，放入新 group，其余后移；子节点 **保留原 id**
- 禁止 `actionType: "group"`

## 成功/失败流（对象，不要用裸字符串）

```json
"onSuccess": { "type": "next" }
"onFail": { "type": "stop" }
"onFail": { "type": "pause" }
"onFail": { "type": "goto", "target": "act_signin" }
```

| `type` | 含义 | 其它字段 |
|--------|------|----------|
| `next` | 继续下一节点 | 无 |
| `stop` | 终止任务 | 无 |
| `pause` | 暂停 | 无 |
| `goto` | 跳到指定节点 | **必填** `target`：目标节点 `id`（`act_*` / `grp_*`） |

- 跳转必须用 `{ "type": "goto", "target": "..." }`，禁止写 `"第 3 步"`
- 省略 `onSuccess`/`onFail` 时，后续 App 导入默认按 `next` 处理
- 全部节点 id 定完再写 `target`；`validate` 检查悬空引用

## 坐标与区域

- 点击/滑动/手势：采集分辨率下的**像素**，相对 `resolution`；须满足 `0 ≤ x < width`、`0 ≤ y < height`
- 不要写 `0~1` 比例或百分比。后续 App 导入再转换成内部坐标
- 区域：`searchRegion` / `region` 为 `[left, top, right, bottom]` 像素数组，且 `left < right`、`top < bottom`、宽高 ≥ 2、不越界
- 完整边界表见 [constraints.md](constraints.md)
- 点哪里之前先走 [playbooks/choose-locator.md](playbooks/choose-locator.md)

## 图片

- 路径：`images/{id或语义}_{role}.png`，全小写，仅 `a-z0-9_`
- `imagePath` 必须匹配 `images/<name>.png`，禁止 `..`
- 模板必须是小图；整屏图不要进 `images/`

## 节点字段约定（clickNode / scrollRow / when.node / extract.node）

- dump 的 `depth` 写入 `nodeDepth`；窗口根为 **1**，子节点从 2 起
- App 缺省深度是 `1`，漏写会去根节点找，几乎一定失败
- `packageName` + `nodeClass` 必填；`clickNode` / `when.node` 还须 `nodeId` / `nodeText` / `nodeDesc` 之一
- `scrollRow.nodeDepth` 必须是整数，不能写 `"10-15"`；`scrollRow.nodeIndex` 省略或 `0` 表示第一个，不能写 `-1`
- `extract.mode=node` 必须写稳定 `nodeId`，不能按 `nodeText` / `nodeDesc` 提取
- 先 `tool.py dump-ui --query`，不要把完整 nodes.json 读进对话，也不要用内部 `@type` 或 Long id
