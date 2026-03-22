# Mobile Cloud MCP Server

一个基于 Model Context Protocol (MCP) 的移动云管理服务器，支持管理中国移动云（China Mobile Cloud）的各种云服务。

## 功能特性

- **云服务器管理**：创建、启动、停止、重启云服务器实例
- **弹性IP管理**：申请、绑定、解绑、释放弹性IP
- **云硬盘管理**：创建、挂载、卸载、删除云硬盘
- **网络管理**：管理VPC、子网、安全组
- **负载均衡管理**：管理负载均衡器和监听器
- **对象存储管理**：管理云存储桶和对象
- **监控告警**：获取云资源监控数据和告警信息
- **账单查询**：查询云资源使用情况和费用

## 快速开始

### 安装依赖

```bash
# 安装 Python 依赖
pip install -r requirements.txt

# 或者使用 Poetry
poetry install
```

### 配置认证

创建 `.env` 文件：

```bash
MOBILE_CLOUD_ACCESS_KEY_ID=your_access_key_id
MOBILE_CLOUD_SECRET_ACCESS_KEY=your_secret_access_key
MOBILE_CLOUD_REGION=cn-north-1
MOBILE_CLOUD_ENDPOINT=https://ecs.10086.cn
```

### 运行服务器

```bash
# 直接运行
python -m src.mobile_cloud_mcp_server

# 使用 MCP 客户端
uvx mcp run src.mobile_cloud_mcp_server
```

## 支持的 MCP 工具

### 计算服务
- `list_instances` - 列出云服务器实例
- `create_instance` - 创建云服务器实例
- `start_instance` - 启动云服务器
- `stop_instance` - 停止云服务器
- `reboot_instance` - 重启云服务器
- `delete_instance` - 删除云服务器

### 网络服务
- `list_vpcs` - 列出VPC网络
- `list_subnets` - 列出子网
- `list_security_groups` - 列出安全组
- `list_elastic_ips` - 列出弹性IP
- `allocate_elastic_ip` - 申请弹性IP
- `bind_elastic_ip` - 绑定弹性IP
- `unbind_elastic_ip` - 解绑弹性IP

### 存储服务
- `list_volumes` - 列出云硬盘
- `create_volume` - 创建云硬盘
- `attach_volume` - 挂载云硬盘
- `detach_volume` - 卸载云硬盘
- `list_buckets` - 列出存储桶
- `list_objects` - 列出存储对象

### 负载均衡
- `list_load_balancers` - 列出负载均衡器
- `list_listeners` - 列出监听器

### 监控告警
- `list_monitoring_metrics` - 列出监控指标
- `get_metric_data` - 获取监控数据
- `list_alarms` - 列出告警规则

### 费用管理
- `get_billing_overview` - 获取账单概览
- `get_resource_cost` - 获取资源费用

## 配置选项

| 环境变量 | 描述 | 默认值 |
|---------|------|--------|
| MOBILE_CLOUD_ACCESS_KEY_ID | 移动云访问密钥ID | 必填 |
| MOBILE_CLOUD_SECRET_ACCESS_KEY | 移动云访问密钥 | 必填 |
| MOBILE_CLOUD_REGION | 区域 | cn-north-1 |
| MOBILE_CLOUD_ENDPOINT | API端点 | https://ecs.10086.cn |
| MOBILE_CLOUD_PROJECT_ID | 项目ID | 可选 |
| LOG_LEVEL | 日志级别 | INFO |

## 开发

### 项目结构

```
mobile-cloud-mcp-server/
├── src/
│   └── mobile_cloud_mcp_server/
│       ├── __init__.py
│       ├── __main__.py
│       ├── config.py
│       ├── client.py
│       ├── server.py
│       └── tools/
│           ├── __init__.py
│           ├── compute_tools.py
│           ├── network_tools.py
│           ├── storage_tools.py
│           ├── loadbalancer_tools.py
│           ├── monitoring_tools.py
│           └── billing_tools.py
├── tests/
├── pyproject.toml
├── requirements.txt
├── .env.example
└── README.md
```

### 添加新工具

1. 在 `src/mobile_cloud_mcp_server/tools/` 目录下创建新模块
2. 实现工具函数，使用 `@mcp.tool()` 装饰器
3. 在 `server.py` 中注册工具

## 许可证

Apache License 2.0

## 贡献

欢迎提交 Issue 和 Pull Request。

## 支持

- 文档：[移动云官方文档](https://cloud.10086.cn/doc)
- 问题：[GitHub Issues](https://github.com/[your-username]/mobile-cloud-mcp-server/issues)
- 讨论：[GitHub Discussions](https://github.com/[your-username]/mobile-cloud-mcp-server/discussions)