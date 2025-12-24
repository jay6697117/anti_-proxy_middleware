# Proxy Middleware 管理指南

本文档介绍如何启动、停止和管理 Antigravity Proxy Middleware (`proxy_middleware.py`)。

该代理监听端口 **8046**，将请求转发至 **8045**，并在此过程中清洗数据（例如移除 `exclusiveMinimum` 字段）。

## 1. 快速开始

### 启动代理
运行以下脚本启动代理服务：

```bash
chmod +x start_proxy.sh
./start_proxy.sh
```

启动后，日志将输出到当前目录下的 `proxy_middleware.log`。

### 停止代理
运行以下脚本停止代理服务：

```bash
chmod +x stop_proxy.sh
./stop_proxy.sh
```

## 2. 验证状态

### 检查进程
你可以通过 `lsof` 命令查看端口占用情况：

```bash
lsof -i :8046
```

### 查看日志
实时查看代理运行日志：

```bash
tail -f proxy_middleware.log
```

## 3. 测试连接

确保代理启动后，你可以运行测试脚本：

```bash
python3 test_8046.py
```

## 4. 高级配置

你可以通过环境变量配置代理的行为：

- `PROXY_PORT`: 代理监听端口 (默认: 8046)
- `UPSTREAM_BASE_URL`: 上游目标地址 (默认: http://127.0.0.1:8045)

**示例：修改上游地址**

```bash
export UPSTREAM_BASE_URL="http://127.0.0.1:9000"
./start_proxy.sh
```

## 5. 文件说明

- `proxy_middleware.py`: 代理服务的核心 Python 代码。
- `start_proxy.sh`: 启动脚本，使用 `nohup` 后台运行。
- `stop_proxy.sh`: 停止脚本，通过查找端口 PID 终止进程。
- `test_8046.py`: 连接到 8046 端口的测试脚本。
