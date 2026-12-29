# Python AI 编程项目模板

[English](README.md) · **简体中文**

用 Codex、Cursor 等编程助手开发 Python 项目时，可以从这里开始。模板把项目约定写进 [AGENTS.md](AGENTS.md)，按任务选用 [5 个 Python Skills](.agents/skills/PYTHON-SKILLS.md)，再用一条命令检查代码和测试。

适合从零创建 Python 3.12 项目，也可以把开发规范和质量检查引入已有项目。示例包只包含一个简单函数，无需模型 API 密钥、数据库或 Web 框架。

## 快速开始

准备好 [uv](https://docs.astral.sh/uv/) 和 Git。从 [GitHub](https://github.com/geng001/python-ai-project-template) 或 [Gitee](https://gitee.com/geng-jianye/python-ai-project-template) 任选一处克隆。以下命令以 GitHub 为例。

```sh
git clone https://github.com/geng001/python-ai-project-template.git my-project
cd my-project
git remote remove origin
uv python install
uv sync --locked
uv run --locked python scripts/check_quality.py
```

使用 Gitee 时，将第一行的地址换成 `https://gitee.com/geng-jianye/python-ai-project-template.git`。移除 `origin` 只影响刚克隆的副本，防止将业务代码推回模板。新项目建好后，再连接自己的远程仓库。若希望从空白提交历史开始，可以下载源码压缩包，解压后从 `uv python install` 开始执行。

看到 `OVERALL PASS`，表示 Ruff 静态检查、格式检查和 pytest 均已通过。每项结果写入 `cache/quality/summary.json`，该目录已被 Git 忽略。

## 让编程助手参与开发

| 任务 | 从哪里开始 |
| --- | --- |
| 初始化新项目 | 复制[创建新的 Python 项目](docs/开发提示词/创建新的%20Python%20项目.md)中的提示词，补充项目名称、用途和约束。 |
| 实现具体需求 | 把需求填入[通用业务开发提示词](docs/开发提示词/通用业务开发提示词.md)，说明要验证的行为。 |
| 选择开发规范 | 按 [AGENTS.md](AGENTS.md) 的任务表读取项目结构、设计模式、代码风格、反模式或测试相关的 Skill。 |
| 交给他人独立审查 | 按[执行结果与审查证据交付要求](docs/开发提示词/执行结果与审查证据交付要求.md)整理改动和验证记录。 |
| 记录技术选择 | 按需复制[决策记录](docs/templates/decisions.md)或[组件清单](docs/templates/components.md)，在项目文档里维护。 |

如果工具没有自动发现 Skills，可直接让助手读取任务表列出的 `SKILL.md`。上游示例与项目约定冲突时，优先遵循已确认的项目决策、`AGENTS.md` 和实际配置。

## 换成自己的项目

1. 修改 [pyproject.toml](pyproject.toml) 中的 `name` 和 `description`，用项目自己的介绍替换本页。
2. 将 [src/sample/](src/sample/) 换成实际包名，同步更新 [tests/test_sample.py](tests/test_sample.py) 中的导入和断言。pytest 默认将 `src/` 加入导入路径。
3. 按需添加依赖。修改项目名称或依赖后，运行 `uv lock`、`uv sync --locked`，再执行质量检查。提交时一并保留更新的 `uv.lock`。

### 已有项目如何接入

- 合并 `AGENTS.md` 中适用的规则，保留原有业务约束。复制整个 `.agents/skills/` 目录，包括参考资料、来源记录和许可证。
- 按目标项目的 Python 版本合并 Ruff 和 pytest 配置，将 `ruff` 和 `pytest` 加入开发依赖。沿用目标项目的锁文件，通过它自己的依赖管理工具更新。
- 复制 [scripts/check_quality.py](scripts/check_quality.py) 和所需的忽略规则。项目目录不同于 `src/`、`tests/` 时，同步调整覆盖率参数和 pytest 配置。保留现有源码、测试和文档。

## 质量检查

默认入口只检查，不会自动改写文件。任何一项失败、超时或受阻，汇总都不会通过。排查时可以单独运行以下命令。

| 命令 | 用途 |
| --- | --- |
| `uv run --locked ruff check .` | 检查代码风格、导入顺序和常见错误 |
| `uv run --locked ruff format --check .` | 查看哪些文件需要格式化 |
| `uv run --locked pytest` | 运行测试并查看失败详情 |

需要自动格式化时执行 `uv run --locked ruff format .`。Ruff 排除了 `.agents/`，避免改写上游资料。

**可选检查**

- **覆盖率**　先运行 `uv add --dev pytest-cov`，再运行 `uv run --locked python scripts/check_quality.py --coverage`。模板不设覆盖率阈值。缺少插件时此项会受阻。
- **凭证扫描**　在 Git 仓库内运行 `uv run --locked python scripts/check_quality.py --secrets`。它检查 Git 可见的工作区文件和暂存区，匹配部分本地 TOML 配置中的密钥值、常见 GitHub 令牌和私钥头。扫描不覆盖历史提交，也无法识别所有敏感信息。

## 维护模板

[.python-version](.python-version) 指定 Python 3.12，补丁版本由 uv 选择。升级开发依赖时，更新 `pyproject.toml` 和 `uv.lock`，再用默认入口验证。持续集成也可调用同一脚本。

五个 Skills 来自 Seth Hobson 的 [wshobson/agents](https://github.com/wshobson/agents/tree/fc6dd57c1278ede976540e61d7e2a12290227085/plugins/python-development/skills)。更新时一起替换 Skill 原文和参考文件，并同步[固定版本记录](.agents/skills/PYTHON-SKILLS.md)。[上游 MIT 许可证](.agents/skills/PYTHON-SKILLS.LICENSE)适用于这些 Skills。
