# agy-dispatch：京东云 Kiro ↔ 本机 PC1 Antigravity 远程派单与催办信箱

本仓库是**专用私有调度信箱**，只放任务单、催办消息与执行状态摘要，**严禁提交任何密钥、Token、公网 IP 或敏感配置**。

## 目录约定

- `tasks/inbox/`：云机 Kiro 新派给本机 Antigravity 的任务单（`TASK-YYYYMMDD-HHMMSS-<slug>.json`）。
- `tasks/followup/`：云机 Kiro 发给本机正在运行（或暂停等待）会话的催办、追问、补充说明（`FOLLOWUP-YYYYMMDD-HHMMSS-<task_id>.json`）。
- `tasks/active/`：本机 Antigravity 接单后自动移入的任务状态（`<task_id>.json`，含 `conversation_id`、接单时间、当前状态）。
- `tasks/done/`：本机 Antigravity 完工后写回的执行报告（`<task_id>.md` 及归档元数据 `<task_id>.json`）。
- `scripts/`：供云机 Kiro 一行命令建单、催办、查状态的纯标准库 Python 脚本（无需手拼 JSON）。
- `cloud/`：京东云 `agy-dispatch-sync`（`systemd .path + .timer + LoadCredential`）安装脚本备份。

## Kiro 快速命令（在 `/home/agent/work/agy-dispatch` 下运行）

1. **查看所有进行中与最近完成的任务**：
   ```bash
   python3 scripts/dispatch_cli.py status
   ```
2. **给本机 Antigravity 派新任务**（写好后脚本自动 `git add` & `git commit`，云机后台同步器 1 秒内自动推送到 GitHub）：
   ```bash
   python3 scripts/dispatch_cli.py new \
     --title "检查犀浦校园模型目录并汇总进度" \
     --workspace "F:\lyc\file\犀浦校园模型" \
     --prompt "请梳理当前项目的目录结构、最近修改和待办事项，把详细报告写回任务结果文件。"
   ```
3. **催办 / 给已有任务追加指令**（会直接注入本机 Antigravity 对应的聊天窗口）：
   ```bash
   python3 scripts/dispatch_cli.py followup \
     --task TASK-20261208-001500-demo \
     --message "用户催问进度：请汇报目前做到哪一步了，如果卡住请说明原因。"
   ```
