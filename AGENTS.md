# Python 项目开发指令

优先保证行为正确、代码清晰、验证可重复。项目已确认的决策、本文和可执行配置优先于上游 Skills 中的建议和示例。二者冲突时指出证据和受影响行为，先完成可以独立推进的工作。修改测试时保留有效断言，不以测试迁就未确认的口径。

## Python Skills

按任务读取下表的 `SKILL.md`。需要示例时再读其中引用的资料。来源、固定版本和许可证见 [上游说明](.agents/skills/PYTHON-SKILLS.md)。

| 场景 | 读取 |
| --- | --- |
| 新模块、目录与依赖边界 | [project-structure](.agents/skills/python-project-structure/SKILL.md)、[design-patterns](.agents/skills/python-design-patterns/SKILL.md) |
| 架构设计与重构 | [project-structure](.agents/skills/python-project-structure/SKILL.md)、[design-patterns](.agents/skills/python-design-patterns/SKILL.md)、[anti-patterns](.agents/skills/python-anti-patterns/SKILL.md) |
| Python 编写与修改 | [code-style](.agents/skills/python-code-style/SKILL.md)、[anti-patterns](.agents/skills/python-anti-patterns/SKILL.md) |
| 测试与回归 | [testing-patterns](.agents/skills/python-testing-patterns/SKILL.md) |

代码审查按影响范围选用。只改配置或文档时，按实际需要读取。文件或函数长度、示例分层、逐模块 `__all__`、全仓类型严格模式、覆盖率阈值和示例依赖都是参考。工程门槛以本仓库的配置和检查入口为准。

## 实现

- 先按需求判断目标设计，再决定怎么实施。授权范围内，有实际收益时可以重构内部实现。涉及破坏兼容性、数据迁移或已确认契约变更时，先写明影响并取得相应授权。按真实职责拆分，只保留当前需求所需的最小抽象，并保留有价值的数据和用户已有改动。
- 已有成熟库或项目里已有的能力能够覆盖需求时，直接复用，并写明适用边界。不为了目录看起来完整、照搬框架示例，或只有一个调用方，而增加一层包装。首次需要记录组件时，把 [docs/templates/components.md](docs/templates/components.md) 复制到项目正式文档位置再填写；之后只维护那份正式清单。尚未使用的功能或组件不单独建空白文档。接入、替换或移除组件，以及变更关键版本或许可边界时，更新正式清单的受影响条目，并记下实际调用与验证结果。
- 业务规则、字段、单位、时间和失败时的行为，以本项目已确认的文档和代码为准。证据不足时先补证或标明缺口，不把猜测写成已经确认的行为。
- 凭证只放在本地配置和必须使用它的调用里。日志、接口响应、测试报告和 Git 中不得出现凭证。测试使用临时数据和受控替身。真实数据和本地私有配置不能当作可以随便清理的临时文件。

## 检查与交付

- 安装依赖使用 `uv sync --locked`。解释器版本以 [.python-version](.python-version) 为准。
- 默认质量入口是 `uv run --locked python scripts/check_quality.py`。它执行 Ruff 检查、Ruff 格式检查和 pytest。任何一项失败、超时或没有执行，汇总结果都不是通过。
- `uv run --locked python scripts/check_quality.py --coverage` 只做覆盖率诊断，不设百分比门槛，也不能代替针对行为的断言。未安装可选的 pytest-cov 时，这一项记为未执行。
- 先做出能够暴露缺陷的复现，再改实现。按改动的影响运行相关测试和默认质量入口。
- 普通改动说明实际修改、关键决定、验证结果和未验证项。需要交给无法访问工作区的审查者，或改动涉及行为、数据、安全、持久化、对外接口时，按[执行结果与审查证据交付要求](docs/开发提示词/执行结果与审查证据交付要求.md)提供证据。简单任务不制作压缩包，也不把当次报告写进长期文档。
- 命令、配置或已确认的行为发生变化时，更新对应文档。不添加没有用途的空文档。

具体业务规则、技术选型和验收范围写在该项目自己的文档里。
