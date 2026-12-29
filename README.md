# Python project template for AI coding assistants

**English** · [简体中文](README.zh-CN.md)

Start with a working Python 3.12 project and one command to run Ruff and pytest. The sample package has a single [greeting function](src/sample/greet.py), so you can check your setup before writing any application code. You don't need an API key, a database, or a web framework.

If you use Codex, Cursor, or another coding assistant, [AGENTS.md](AGENTS.md) points it to [five Python skills](.agents/skills/PYTHON-SKILLS.md) for different tasks. The project instructions and prompt templates are in Chinese. You can run the checks without a coding assistant.

## Start a new project

You'll need Git and [uv](https://docs.astral.sh/uv/). Run these commands in the directory where you want to create `my-project`.

```sh
git clone https://github.com/geng001/python-ai-project-template.git my-project
cd my-project
git remote remove origin
uv python install
uv sync --locked
uv run --locked python scripts/check_quality.py
```

Removing `origin` disconnects the new copy from the template. Add your own remote when you're ready to push. To start with an empty Git history, download and extract the source archive instead, then start at `uv python install`. You can also clone the [Gitee mirror](https://gitee.com/geng-jianye/python-ai-project-template).

Look for **`OVERALL PASS`**. It means linting, formatting checks, and tests all passed. The script writes individual results to `cache/quality/summary.json`, which Git ignores.

### Make it yours

1. Set `name` and `description` in [pyproject.toml](pyproject.toml) and replace this README with your own.
2. Rename [src/sample/](src/sample/) and update the imports and assertions in [tests/test_sample.py](tests/test_sample.py). Pytest already includes `src/` on its import path.
3. Add any dependencies you need. After changing the package name or dependencies, run `uv lock`, then `uv sync --locked`. Run the checks again and commit the updated `uv.lock`.

## Give your assistant a first task

Here's a small change you can try before replacing the example package.

```text
Read AGENTS.md. Add a test for greet("Geng") that expects "Hello, Geng".
Run the project's quality checks and show me the result.
```

For a larger task, pick the relevant starting point below. If your assistant doesn't discover skills automatically, ask it to read the `SKILL.md` files listed for the task in `AGENTS.md`.

| Task | Where to start |
| --- | --- |
| Set up a project | Fill in the project name, purpose, and constraints in the [setup prompt](docs/开发提示词/创建新的%20Python%20项目.md). |
| Implement a feature | Describe the expected behavior in the [development prompt](docs/开发提示词/通用业务开发提示词.md). |
| Choose a skill | The [task table](AGENTS.md) covers project structure, design patterns, code style, common pitfalls, and testing. |
| Prepare a review | Use the [review guide](docs/开发提示词/执行结果与审查证据交付要求.md) to document the changes and how you verified them. |
| Record a technical decision | Copy the [decision log](docs/templates/decisions.md) or [component list](docs/templates/components.md) when you need it. |

When an upstream example conflicts with your project's decisions, follow your own agreed rules, `AGENTS.md`, and configuration.

## Use the checks in an existing project

- Merge the relevant instructions into your own `AGENTS.md`. Copy the entire `.agents/skills/` directory so the references, source notes, and license stay together.
- Add `ruff` and `pytest` to your development dependencies. Adapt their settings to your Python version and update your existing lockfile with your package manager.
- Copy [scripts/check_quality.py](scripts/check_quality.py) and the relevant [.gitignore](.gitignore) entries. Adjust the pytest paths and coverage arguments if your layout differs from `src/` and `tests/`. Keep your own source files, tests, and docs.

## Run individual checks

The default command leaves your source files untouched. A failure, a timeout, or a check that couldn't run prevents an overall pass.

| Command | What it checks |
| --- | --- |
| `uv run --locked ruff check .` | Lint rules and import order |
| `uv run --locked ruff format --check .` | Files that need formatting |
| `uv run --locked pytest` | Tests and individual failures |

To apply formatting, run `uv run --locked ruff format .`. Ruff skips `.agents/` so it leaves the bundled skills alone.

### Optional checks

**Coverage.** Install the plugin with `uv add --dev pytest-cov`, then run `uv run --locked python scripts/check_quality.py --coverage`. There's no minimum coverage threshold. Without the plugin, the check reports that it's blocked.

**Secrets.** In a Git repository, run `uv run --locked python scripts/check_quality.py --secrets`. It checks Git-visible working files and staged content for selected values from local TOML settings, common GitHub token formats, and private key headers. It skips commit history and can miss sensitive data.

## Maintain the template

[.python-version](.python-version) selects Python 3.12 and uv picks the patch release. When upgrading development dependencies, update both `pyproject.toml` and `uv.lock`. Run the same quality script locally and in CI.

The five skills come from Seth Hobson's [wshobson/agents](https://github.com/wshobson/agents/tree/fc6dd57c1278ede976540e61d7e2a12290227085/plugins/python-development/skills). Update the skill files, their references, and the [pinned revision](.agents/skills/PYTHON-SKILLS.md) together. The [upstream MIT license](.agents/skills/PYTHON-SKILLS.LICENSE) applies to those skills.
