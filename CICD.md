# CI/CD 自动发布配置

本项目已配置 GitHub Actions 实现自动化测试和发布。

## 🚀 自动发布流程

### 1. 配置 PyPI Trusted Publishing

本仓库使用 **PyPI Trusted Publishing**，不再需要长期保存的 `PYPI_API_TOKEN`。

首次配置时，在 PyPI 项目页中添加一个 Trusted Publisher：

1. 打开 PyPI 项目设置中的 Publishing 配置
2. 添加 GitHub Actions publisher
3. 填写：
   - **Owner**: `langlink-localization`
   - **Repository name**: `xliff-mcp-server`
   - **Workflow name**: `publish-to-pypi.yml`
   - **Environment name**: `pypi`
4. 保存后，GitHub Actions 即可通过 OIDC 发布，无需仓库 secret

### 2. 准备版本 PR

1. 安装开发依赖。在干净的版本分支上运行 `./release.sh`，输入不含 `v` 前缀的新版本号。脚本只修改 `pyproject.toml` 中的项目版本，保留其余内容。
2. 检查变更，运行下方本地验证，按仓库规则提交 PR。确认版本变更通过审查并合入 `main`。
3. 确定需要发布时，在已经过验证的合并提交上创建对应的 `vX.Y.Z` 标签。创建标签会启动真实发布。核实目标提交、版本号和既有标签，不要移动已发布标签。

### 3. 验证和发布

PR、main 和 develop 使用同一份测试工作流。推送 v 开头的标签时，发布工作流复用它。Python 3.10、3.11、3.12、3.14 全部成功后，发布任务才获得 pypi 环境中的 OIDC 权限。

每个版本都执行 Ruff、pytest、样例和构建。随后在全新虚拟环境中安装 wheel，从临时目录启动命令行入口，核对 MCP 版本和工具清单。标签必须与包版本一致。Python 3.11 额外执行 Twine 格式检查，并在发布时上传同一批已验证文件，保留 7 天。只读的测试任务没有发布凭据。

[安装、失败诊断与回退](references/features/verified-wheel.md)

## 📦 发布后

发布成功后，用户可以通过以下方式使用：

### Claude Desktop MCP 配置

```json
{
  "mcpServers": {
    "xliff-mcp": {
      "command": "uvx",
      "args": ["xliff-mcp-server"]
    }
  }
}
```

### 或使用 pipx

```json
{
  "mcpServers": {
    "xliff-mcp": {
      "command": "pipx",
      "args": ["run", "xliff-mcp-server"]
    }
  }
}
```

## 🔧 本地开发

```bash
# 安装开发依赖
pip install -e ".[dev]"

# 本地 lint
ruff check .

# 本地测试
python -m pytest

# 冒烟验证
python test_server.py

# 本地构建
python -m build
```

## 📊 监控发布

- GitHub Actions: https://github.com/langlink-localization/xliff-mcp-server/actions
- PyPI 包页面: https://pypi.org/project/xliff-mcp-server/
- PyPI Trusted Publishing 文档: https://docs.pypi.org/trusted-publishers/using-a-publisher/
