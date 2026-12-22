# Playbook：增量修改已有任务

协议见 [ir-schema.md](../ir-schema.md)。边界见 [constraints.md](../constraints.md)。换成点击类动作时先走 [choose-locator.md](choose-locator.md)。

用户说「改第 3 步」「把点击换成点图」「失败后跳回去」时，改已有 bundle，不要无故重写整份脚本。

## 步骤

1. 确认 `./task_bundle/script.json`（或用户给出的目录）存在；没有则走新建流程。
2. 用 **id** 定位节点。用户说「第 N 步」时，先按当前 `items` 顺序解释给他听，再改对应 id。
3. 只改被点名的字段；未改节点保持原 `id`。优先 `tool.py patch ./task_bundle --id ... --merge '{...}'`。
4. 换成 `clickImage` 时走 [crop-click-image.md](crop-click-image.md)，补 `images/` 文件。
5. 换成 `clickNode` 时重新 `dump-ui`。
6. 删除节点后，检查是否还有 `goto.target` 指向它；有则改 target 或询问用户。
7. `validate` → `pack`。

## 不要做

- 不要把所有 id 重排成 `act_1`、`act_2`。
- 不要为了「看起来整齐」改写用户没要求的步骤。
