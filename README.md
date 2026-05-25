# multi-agent-reviewer

[![CI](https://github.com/thiagoger/multi-agent-reviewer/actions/workflows/ci.yml/badge.svg)](https://github.com/thiagoger/multi-agent-reviewer/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

**One file, many opinions.** Instead of one giant linter, this runs a team of small, focused reviewer agents over your code and merges what they find. Want a new perspective? Write one class.

```console
$ agent-review ./src

Review: 3 finding(s) {'critical': 1, 'medium': 1, 'low': 1}
  [critical] src/config.py:12 (secrets) possible hardcoded credential committed in source
  [medium  ] src/api.py:88 (complexity) function 'handle_request' is 74 lines (> 60); consider splitting
  [low     ] src/api.py:5 (todos) TODO left in code: drop the legacy path
```

I build multi-agent review pipelines at work, where several independent critics look at the same artifact and a coordinator merges their verdicts. This is that pattern, distilled and open: a clean fan-out / merge engine with three dependency-free reviewers in the box.

## How it works

```mermaid
flowchart LR
    F[file] --> E{ReviewEngine}
    E --> S[secrets<br/>agent]
    E --> T[todos<br/>agent]
    E --> C[complexity<br/>agent]
    S --> R[merged report<br/>sorted by severity]
    T --> R
    C --> R
```

A reviewer is anything with `review(path, text) -> list[Finding]`. The engine fans each file out to every reviewer and collects the findings. Adding a reviewer never touches the others.

## Built-in agents

| agent | flags | severity |
|-------|-------|----------|
| `secrets` | AWS keys, GitHub/Slack/OpenAI tokens, private keys, hardcoded passwords | critical |
| `complexity` | Python functions longer than 60 lines | medium |
| `todos` | TODO / FIXME / HACK / XXX markers | low to medium |

## Use it

```bash
pip install git+https://github.com/thiagoger/multi-agent-reviewer.git

agent-review ./src                       # review a folder
agent-review file.py --min high          # only high + critical
agent-review ./src --fail-on critical    # exit 1 if any critical (drop into CI)
```

As a library, with your own reviewer mixed in:

```python
from agent_reviewer import ReviewEngine, Finding, default_reviewers

class LicenseHeaderReviewer:
    name = "license-header"
    def review(self, path, text):
        if path.endswith(".py") and "SPDX-License-Identifier" not in text:
            return [Finding(self.name, "low", path, 1, "missing SPDX license header")]
        return []

engine = ReviewEngine([*default_reviewers(), LicenseHeaderReviewer()])
print(engine.review_paths(["src/app.py"]))
```

## Bringing an LLM agent

The interface is deliberately tiny so an LLM-backed critic drops straight in: implement `review()`, call your model of choice, and map its response to `Finding` objects. The engine treats it like any other reviewer, no special casing.

## Tests

```bash
pip install -e . pytest
pytest -q
```

Every reviewer and the engine are covered. CI runs the suite on Python 3.10 to 3.13 and then runs the reviewer on its own source.

## License

MIT.
