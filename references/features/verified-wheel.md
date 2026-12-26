# 发布前核实安装包

## Sub-features

- 贡献者在 PR 中验证本地构建产物。
- 发布维护者用同一流程验证版本标签和待发布制品。
- 只有发布任务能使用 pypi 环境的 OIDC 身份。

## How to get to it

1. 从干净工作树安装开发依赖、build 和 twine。
2. 打开 Tests 查看四个 Python 版本的结果。
3. 正式发布时检查发布工作流读取的制品名称和版本。

## 怎么验证

在 Linux 或 macOS 的仓库根目录运行以下命令。先确认 dist 目录没有旧文件。

```bash
python -m pytest -q
python -m build
python -m twine check dist/*
wheel_env=$(mktemp -d)
python -m venv "$wheel_env"
"$wheel_env/bin/python" -m pip install dist/*.whl
"$wheel_env/bin/python" -I tests/check_installed.py
```

成功时输出版本和非零工具数。使用 GITHUB_REF_TYPE=tag 和不匹配的 GITHUB_REF_NAME 重跑最后一行，应返回非零退出码。重新启动后仍应能发现文件处理、TMX 校验和服务信息工具。

在干净的版本分支用 `./release.sh` 准备版本号。检查 `git diff -- pyproject.toml`，确认它只改项目版本。`python -m pytest -q tests/test_release_preparation.py` 在隔离目录覆盖脏工作树、主干、游离提交、非法版本和重复版本，禁止隐含的 Git 写入。

## Gotchas

- 直接在源码目录导入模块可能掩盖缺失的 wheel 文件。冒烟从临时目录启动已安装的命令。
- 入口缺失、超时、标签不匹配或工具缺失都必须阻断发布。测试无需真实翻译文件。
- 停在构建阶段时保留上一版本。已经发布的版本需按维护者流程发布修正版本，禁止改写现有标签。
