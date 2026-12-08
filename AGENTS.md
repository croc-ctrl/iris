# Iris — Agent Development Instructions

## Project context

Read `PROJECT_SPEC.md` before making substantive architectural or functional changes.

Preserve the project's privacy, safety and local-inference requirements.

## Development environment

- Use the uv-managed Python environment.
- Execute Python commands using `uv run`.
- Manage dependencies using `uv add` and `uv remove`.
- Maintain `pyproject.toml` and `uv.lock`.
- Do not install dependencies into the system Python environment.
- Support Apple Silicon and MPS acceleration, with CPU fallback where appropriate.

## Repository organization

- `src/iris/`: reusable, production-quality Python code.
- `notebooks/`: interactive exploratory analysis.
- `experiments/`: reproducible experiments and research scripts.
- `tests/`: automated tests.
- `configs/`: non-sensitive configuration.
- `data/`: local experimental data.
- `artifacts/`: generated model and experiment outputs.

## Engineering principles

- Prefer simple, readable implementations.
- Avoid speculative abstractions and premature optimization.
- Introduce architectural complexity only when justified by functional requirements or empirical results.
- Keep experimental code separate from reusable production components.
- Use explicit interfaces between major system components.
- Use type annotations for production interfaces.
- Document non-obvious implementation decisions and tensor dimensions.
- Do not introduce new dependencies without explaining their purpose.

## AI/ML experimentation

- Support Jupyter notebooks and Python scripts with `# %%` cells.
- Make experimental configurations and evaluation parameters explicit.
- Record model versions, datasets and relevant hyperparameters.
- Measure performance rather than assuming optimizations are beneficial.
- Distinguish observed experimental results from hypotheses.
- Promote validated experimental implementations into `src/iris/` when appropriate.

## Testing and quality

Use the repository Makefile:

- `make sync`: synchronize dependencies.
- `make lint`: check linting.
- `make format`: format code and organize imports.
- `make test`: run tests.
- `make check`: run all quality checks.

Run relevant tests after changes and run `make check` before declaring implementation work complete.

Unit tests must not require access to a physical camera, network service or model download.

## Privacy and safety

- Never hardcode camera credentials.
- Never commit secrets, captured video, sensitive images or private observational data.
- Do not introduce external inference APIs or telemetry without explicit approval.
- Do not persist video frames or derived observations without explicit authorization.
- Keep automated tests independent of sensitive real-world data.
- Identify privacy and security implications of architectural changes.

## Collaboration and Git

- Inspect existing code before modifying it.
- Preserve working functionality.
- Prefer small, focused changes.
- Do not modify unrelated files.
- Do not silently change project requirements.
- Surface important architectural decisions, assumptions and trade-offs.
- Do not commit or push changes unless requested.
- Report completed changes, verification results and unresolved issues.

## Development philosophy

Optimize for learning, development momentum and empirical understanding.

The goal is not merely to generate working code, but to develop a well-understood, maintainable visual intelligence system.

## Codex Task Conventions

- Read relevant specs before changing code.
- Before broad changes, inspect the existing structure.
- Read every relevant file in full before editing it.
- Do not create placeholder files unless they are useful indexes or governance docs.
- Never push to GitHub unless the user explicitly asks.
- Never use `git add .`.
- When staging files, add each file explicitly by path.
- Keep `.gitignore` up to date so generated files and local dependency folders do not pollute git status.
- Report files moved, renamed, created, archived, and needing review.
- Do not overwrite or revert existing user changes without explicit approval.
- Do not weaken tests, linting rules, or validation checks simply to make checks pass.
- Distinguish verified results from assumptions and untested functionality in task completion reports.