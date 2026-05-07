---
name: python-type-safety
description: |
  Enforces type-safe Python patterns — type hints, dataclasses, Pydantic at boundaries, generators, ruff.
  Use PROACTIVELY when writing or reviewing Python code for data engineering, pipelines, parsers, or API handlers.
---

# Python Type Safety

All Python code produced by AgentSpec agents follows these rules. No exceptions for "quick scripts."

## Type Hints — Required on Every Function

```python
# WRONG
def process(data, config):
    return data

# RIGHT
def process(data: list[dict[str, Any]], config: PipelineConfig) -> ProcessResult:
    return ProcessResult(rows=data)
```

## Modern Syntax (Python 3.10+)

| Construct | Use | Avoid |
|-----------|-----|-------|
| Union | `str \| None` | `Optional[str]` |
| Collections | `list[str]`, `dict[str, int]` | `List[str]`, `Dict[str, int]` |
| Tuple | `tuple[int, str]` | `Tuple[int, str]` |
| Callable | `Callable[[str], bool]` | same — no change |
| Any | Only at system boundaries | Spreading it everywhere |

```python
# WRONG
from typing import Optional, List, Dict
def get_records(ids: List[int]) -> Optional[Dict[str, Any]]:
    ...

# RIGHT
def get_records(ids: list[int]) -> dict[str, Any] | None:
    ...
```

## Dataclasses Over Dicts for Structured Data

```python
# WRONG — loose dict
record = {"id": 1, "name": "foo", "value": 3.14}

# RIGHT — frozen dataclass
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class Record:
    id: int
    name: str
    value: float
```

- `frozen=True` — immutable, hashable, safe to use as dict keys or in sets
- `slots=True` — ~30% memory reduction for large collections

## Pydantic Only at Validation Boundaries

Pydantic is for **external input**: API payloads, config files, CLI args, user input. Internal data flows use dataclasses.

```python
# Boundary — parse external config with validation
from pydantic import BaseModel, field_validator

class PipelineConfig(BaseModel):
    source_table: str
    batch_size: int = 1000
    dry_run: bool = False

    @field_validator("batch_size")
    @classmethod
    def must_be_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("batch_size must be positive")
        return v

# Internal — use dataclass
@dataclass(frozen=True)
class BatchResult:
    rows_processed: int
    errors: list[str]
    duration_ms: float
```

## Generators for Large Data

```python
# WRONG — loads entire file into memory
def read_records(path: Path) -> list[Record]:
    return [parse(line) for line in path.read_text().splitlines()]

# RIGHT — generator pipeline, constant memory
from collections.abc import Generator

def read_records(path: Path) -> Generator[Record, None, None]:
    with path.open() as f:
        for line in f:
            yield parse(line.strip())
```

## Specific Exception Types

```python
# WRONG — bare exception
try:
    process(record)
except Exception as e:
    print(f"Error: {e}")

# RIGHT — specific hierarchy
class PipelineError(Exception):
    pass

class ValidationError(PipelineError):
    def __init__(self, field: str, value: object, reason: str) -> None:
        super().__init__(f"{field}={value!r}: {reason}")
        self.field = field
        self.value = value

try:
    process(record)
except ValidationError as e:
    logger.warning("validation_failed", field=e.field, value=e.value)
```

## Import Order (ruff / isort)

```python
# 1. stdlib
import json
from pathlib import Path
from typing import Any
from collections.abc import Generator

# 2. third-party
import structlog
from pydantic import BaseModel, field_validator

# 3. local
from .models import Record
from .config import PipelineConfig
```

## Tooling

| Tool | Standard | Config |
|------|----------|--------|
| `ruff` | Lint + format, 88-char line | `pyproject.toml` |
| `mypy` or `pyright` | Strict mode | `pyproject.toml` |
| `isort` | Via ruff's isort rules | — |

Minimal `pyproject.toml`:
```toml
[tool.ruff]
line-length = 88
target-version = "py310"

[tool.ruff.lint]
select = ["E", "F", "I", "UP"]  # UP = pyupgrade (modernizes syntax)

[tool.mypy]
strict = true
python_version = "3.10"
```

## Anti-Patterns

| Never | Instead |
|-------|---------|
| Untyped function signature | Full hints on every param and return |
| `Optional[X]` | `X \| None` |
| `List[X]`, `Dict[K, V]` | `list[X]`, `dict[K, V]` |
| `dict` for structured records | `@dataclass(frozen=True, slots=True)` |
| Pydantic for internal data flow | dataclass |
| `list[Any]` everywhere | Define proper types |
| Bare `except Exception:` in library code | Specific exception subclass |
| Loading all records into memory | Generator pipeline |
