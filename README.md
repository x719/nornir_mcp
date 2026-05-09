# Nornir MCP Server

这是一个基于 **FastMCP** 开发的 Model Context Protocol (MCP) 服务端，它将强大的网络自动化框架 **Nornir** 集成为 AI 的工具。通过此服务，AI 能够直接对网络设备执行命令、下发配置以及保存配置

This is a Model Context Protocol (MCP) server built with **FastMCP**. It integrates the **Nornir** network automation framework as a tool for AI, allowing it to execute commands, apply configurations, and save settings on network devices

---

## ✨ 功能特性 / Features

* **多操作支持 / Multi-Operation:** 支持查询 (send_command)、配置 (send_config) 和保存 (save_config)

* **华为设备优化 / Huawei Optimization:** 自动处理华为设备保存配置时的 [Y/N] 确认提示

    * Automatically handles the [Y/N] confirmation prompt when saving configurations on Huawei devices

* **动态资产管理 / Dynamic Inventory:** 使用临时目录和 SimpleInventory 插件，无需预存设备信息，由 AI 实时提供

    * Uses temporary directories and SimpleInventory, allowing the AI to provide device credentials in real-time without pre-existing host files

* **日志持久化 / Logging:** 自动创建 logs 目录并记录详细的操作日志

    *Automatically creates a logs directory and records detailed operation logs

---

## 🐋 Docker 部署 / Docker Deployment

本项目支持使用 `uv` 镜像进行快速部署
This project supports fast deployment using the `uv` Docker image

### 1. 构建镜像 / Build Image
在项目根目录下运行：
Run in the project root:

```bash
docker build -t nornir-mcp-server .
```

### 2. 启动容器 / Run Container
将容器的 8000 端口映射到主机：
Map port 8000 of the container to your host:

```bash
docker run -d -p 8000:8000 -v $(pwd)/logs:/docker_nornir_mcp/logs --name nornir-mcp nornir-mcp-server
```

### 3. 本地运行 / Local Execution
使用 uv 管理依赖 / Manage dependencies with uv:
```bash
uv sync
uv run runbook.py
```

---

## 🚀 使用方法 / Usage

### 1. 启动服务 / Start the Server
确保容器或本地程序已成功运行，并监听 8000 端口
Make sure the container or local program is running and listening on port 8000

### 2. 在AI Agent中添加服务 / Add to AI Agent
根据你使用的工具，选择对应的配置方式：
Choose the configuration method based on your tool:

```json
{
    "Server Name": "nornir-mcp-server",
    "Server URL": "http://your-ip:8000/mcp",
    "Transport Type": "Streamable HTTP"
}
```
*Note: SSE (Server-Sent Events) is used for HTTP transport*

### 3. 验证连接 / Verify Connection
连接成功后，你会在 Agent 的工具栏看到 run_nornir_task。你可以尝试输入以下指令进行测试：
Once connected, you will see run_nornir_task in the toolset. Try the following prompt:

"帮我查看 192.168.1.1 (huawei) 的接口状态，用户名为 admin，密码admin123。"
"Check the interface status of 192.168.1.1 (huawei) with username admin and password admin123."

---

## 📖 AI 工具说明 / Tool Documentation

服务端向 AI 暴露了工具：`run_nornir_task`。
The server exposes the tool: `run_nornir_task`.

### 参数 / Parameters

* operation_type: 操作类型 (string: send_command, send_config, save_config)。
* hostname: 设备 IP 地址 / Device IP address.
* platform: 设备平台 / Device platform (e.g., huawei, cisco_ios, hp_comware).
* command: 要执行的查询命令 / Command for send_command.
* config_commands: 配置命令列表 / List of commands for send_config (e.g., ["interface vlanif10","description Test"]).

### 项目结构 / Project Structure

```Plaintext
.
├── runbook.py          # 主程序 / Main script
├── Dockerfile          # Docker 配置文件 / Docker configuration
├── .dockerignore       # 排除列表 / Exclusion list
└── logs/               # 日志目录 (挂载点) / Log directory (Mount point)
```

---

## 📝 示例 / Example

**场景：查询接口状态 / Scenario: Check Interface Status**
AI 将自动构造如下调用：
AI will automatically construct the following call:

```json
{
  "operation_type": "send_command",
  "command": "display interface brief",
  "hostname": "192.168.1.1",
  "platform": "huawei",
  "username": "admin",
  "password": "password123"
}
```

---

## ⚠️ 安全警告 / Security Warning

**此服务通过明文传递设备凭据。请务必在受信任的网络环境内运行。**
**This server transmits credentials in plain text. Run only in trusted network environments.**

---