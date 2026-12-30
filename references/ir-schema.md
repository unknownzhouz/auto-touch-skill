# 任务包协议

`protocolVersion` 固定为 **`"1.1"`**。manifest 与 script 都必须写，且保持一致。  
交付：明文目录或普通 zip（无 AES）。草稿目录默认叫 `task_bundle/`，zip 文件名可以按任务命名。包内根目录固定为：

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
  "skillVersion": "1.1.0",
  "createdAt": "2026-03-26T12:00:00Z",
  "generator": "auto-touch-skill",
  "device": { "serial": "emulator-5554", "model": "Pixel" },
  "resolution": { "width": 1080, "height": 2400 },
  "dpi": 480,
  "orientation": "portrait"
}
```

`resolution` / `dpi` 以采集设备为准。宽高都是 `1 ~ 9999`。`script.json` 内应重复写 `resolution` 与 `protocolVersion`，且与 manifest 一致。

## script.json 顶层

| 字段 | 类型 | 说明 |
|------|------|------|
| `protocolVersion` | string | 固定 `"1.1"` |
| `taskId` | integer | 新建为 `0`；从 App 导出时为本机任务 id。再导入时 `0` 新建；非 `0` 且本机仍有该任务时，先询问覆盖原任务，或另存为新任务 |
| `taskName` | string | 任务名（可中文）；不能包含 `/` 或 `\` |
| `description` | string | 可选 |
| `launchType` | string | `immediate`（App「自行选择」，从当前界面启动）\| `homeFirst`（App「从Home启动」，先回桌面）。省略时按 `immediate` |
| `resolution` | object | 必填；`{ width, height }` 像素，须与 manifest 一致 |
| `dpi` | number | 可选 |
| `variables` | array | 可选；`{ id: var_*, type, name?, scope? }`。`type` 为 `text` `number` `position` `area` `picture` `textArray` `numberArray` `time` `timeNow`。`scope` 省略为 `job`；仅用户明确要求时写 `global`。字符串插值写 `@{name}` |
| `textGroups` | array | 可选；`{ id: tg_*, file: files/..., name? }` |
| `items` | array | 顶层节点列表。先用 [action-catalog.md](action-catalog.md) 找到分册，再读该分册字段 |

未知顶层字段会被 validate 拒绝。  
OCR 路径建议显式写 `ocrMode`。省略时按原生默认 `A`。

## 节点公共字段

| 字段 | 说明 |
|------|------|
| `itemType` | 顶层必填：`action` \| `group`。组内子节点默认为 action，可省略 `itemType` |
| `id` | 全局唯一。动作 `act_*`，分组 `grp_*`（推荐语义 slug） |
| `name` | 显示名，可中文 |
| `delayMs` | 执行**前**等待。三种写法只选一种：固定 number、随机 `[min,max]`、或整数 number 变量 `"var_*"` |
| `loop` | 三种写法只选一种：`{ "count": n }`、`{ "min": a, "max": b }`、或 `{ "varId": "var_*" }`。变量必须是整数 number |
| `onSuccess` / `onFail` | **对象**，见下「成功/失败流」 |
| `actionType` | 仅 action；先查 action-catalog，字段在对应分册 |
| `actions` | 仅 group：子动作数组 |
| `enabled` | 可选，默认 true |
| `when` | 可选，简单条件；失败则该节点失败 |

顶层列表字段名必须是 `items`；组内必须是 `actions`。组内可以再套 group。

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
- 子节点保留原 id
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

## 坐标、图片、节点

- 坐标和区域都是采集分辨率像素。不要写 `0~1` 比例或百分比
- 点坐标满足 `0 ≤ x ≤ width`。区域左右/上下允许相等，右下允许等于 `width` / `height`，满屏写 `[0,0,width,height]`
- 模板路径：`images/<name>.png`，必须是小图
- 节点字段从 dump 抄：`depth` 写入 `nodeDepth`，根为 **1**。漏写会按根节点查找
- `extract.mode=node` 建议写稳定 `nodeId`。原生提取编辑和运行时强制的是包名和类名
