# AGENTS.md

1. 请阅读并遵循 `.kiro/steering/dispatch.md` 与 `README.md` 中的派单、催办与安全红线规范。
2. **云端可视化浏览器 (`jd-browser`)**：本机已内置持久化 Google Chrome 可视化浏览器（国内网站直连京东云原生国内 IP，海外网站走美区代理；用户手机/电脑实时接管画面为 `http://10.66.66.1:6080/`）。当用户要求浏览网页、查资料或打开网站时，可直接调用 MCP 工具 `jd_browser_*`（如 `jd_browser_open`、`jd_browser_snapshot`、`jd_browser_click`、`jd_browser_type`）或执行 `/usr/local/bin/jd-browser`。遇到登录或人机验证时严禁绕过，保持页面打开并请用户前往 `http://10.66.66.1:6080/` 手动接管完成。
