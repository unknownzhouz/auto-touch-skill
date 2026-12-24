# Playbook：增量修改已有任务

换成点击类动作时先走 [choose-locator.md](choose-locator.md)。

用户说「改第 3 步」「把点击换成点图」「失败后跳回去」时，改已有 bundle，不要无故重写整份脚本。

## 步骤

1. 确认 `./task_bundle/script.json`（或用户给出的目录）存在；没有则走新建流程。若用户给的是 App 导出的 zip，先解压到工作目录再改。若用户说已经导出到共享文件夹，先按任务包页路径用 adb 列出 zip，再拉取对应文件。
2. 用 **id** 定位节点。用户说「第 N 步」时，先按当前 `items` 顺序解释给他听，再改对应 id。
3. 只改被点名的字段；未改节点、变量、文本组保持原 `id`。`taskId` 原样保留。优先 `tool.py patch ./task_bundle --id ... --merge '{...}'`。
4. 换成 `clickImage` 时走 [crop-click-image.md](crop-click-image.md)，补 `images/` 文件。
5. 换成 `clickNode` 时重新 `dump-ui`。
6. 删除节点后，检查是否还有 `goto.target` 指向它；有则改 target 或询问用户。
7. `validate` → `pack`。App 导出包里出现 `APP_VALUE` warning 是用户在 App 里存下的原值：没点名的步骤原样保留，不要为了消 warning 去改；你改动的步骤要写成合规值。缺 `.capture/nodes.json` 时旧节点只报 warning，新加或改动的节点仍要先 `dump-ui`。把 zip 交回用户；若对方在用共享文件夹，可推回同一目录。告诉用户再导入时，`taskId` 非 0 且本机还有该任务，App 会先询问是否覆盖原任务；确认后更新原任务，不会新建一份；弹窗里也可选「另存为新任务」保留原任务。想直接新建一份，就把 `taskId` 改成 `0`。覆盖时，别的任务也在用的文本组不会被改动或删除，App 会为本任务另建一份。全局文本/数值变量覆盖时只更新名称和默认值，运行中的当前值不变：若用户要新值立刻生效，提醒他在 App 里重置该变量。

## 不要做

- 不要把所有 id 重排成 `act_1`、`act_2`。
- 不要改掉导出包里的 `taskId`、`var_*`、`tg_*`。
- 不要为了「看起来整齐」改写用户没要求的步骤。
