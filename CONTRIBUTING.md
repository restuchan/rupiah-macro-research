# Contributing Guidelines

## 1. Introduction

Contributions to Rupiah Macro Research should support
the project's objectives of transparency, reproducibility,
and methodological consistency.

This document establishes the expected development
and contribution standards.

## 2. Development Environment

The project supports Python 3.12 and 3.13.

Create and activate a virtual environment before
installing project dependencies.

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements-dev.txt
python -m pip install -e .
```

## 3. Branching Strategy

The repository follows a feature-branch workflow.

- `main`: stable project branch.
- `feature/<name>`: new functionality.
- `fix/<name>`: bug fixes.
- `docs/<name>`: documentation updates.
- `refactor/<name>`: structural improvements.

Substantial changes should be developed separately
and reviewed before integration into `main`.

## 4. Commit Convention

Commit messages follow Conventional Commits.

Format:

`<type>: <description>`

Common types:

| Type | Purpose |
|---|---|
| feat | New functionality |
| fix | Bug fixes |
| docs | Documentation |
| test | Testing improvements |
| refactor | Code restructuring |
| chore | Maintenance |
| ci | Continuous integration |
| build | Build configuration |

Commit messages should be concise, descriptive,
and written in English.

## 5. Code Quality

All Python contributions should:

- Follow consistent Python formatting.
- Use descriptive variable and function names.
- Include appropriate documentation.
- Avoid unnecessary code duplication.
- Handle errors explicitly.
- Preserve modular project architecture.

Ruff is used for linting and formatting.

Run:

```bash
ruff check .
ruff format --check .
```

## 6. Testing

Contributions should include appropriate tests.

Run the test suite using:

```bash
pytest
```

Tests should cover relevant functionality,
edge cases, and expected behavior.

Statistical changes should also be evaluated
for numerical and methodological correctness.

## 7. Research Integrity

Contributions involving data or econometric methods
must follow these principles:

- Use identifiable and documented data sources.
- Preserve original measurement definitions.
- Document frequency transformations.
- Avoid unsupported causal claims.
- Report statistical assumptions and limitations.
- Maintain reproducibility of analytical procedures.

Changes to research specifications should include
a clear methodological explanation.

## 8. Pull Requests

Pull requests should include:

- A clear description of the change.
- The reason for the change.
- Relevant implementation details.
- Test results where applicable.
- Documentation updates when necessary.

Large changes should be divided into logical,
reviewable contributions.

## 9. Scope

Contributions should remain consistent with the
project's research objectives and technical design.
