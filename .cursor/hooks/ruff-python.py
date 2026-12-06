#!/usr/bin/env python3
"""Run this repo's Ruff on Python the agent just edited.

Uses the ruff-pre-commit revision in .pre-commit-config.yaml and the rules in
pyproject.toml, so the agent, the editor, and the commit hook stay on one setup.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAX_DETAIL = 4000


def executable(name: str) -> str | None:
    home_binary = Path.home() / ".local" / "bin" / name
    if home_binary.is_file():
        return str(home_binary)
    return shutil.which(name)


def ruff_package() -> str:
    config = ROOT / ".pre-commit-config.yaml"
    lines = config.read_text(encoding="utf-8").splitlines()
    for index, line in enumerate(lines):
        if "astral-sh/ruff-pre-commit" not in line:
            continue
        for follow in lines[index : index + 6]:
            stripped = follow.strip()
            if stripped.startswith("rev:"):
                revision = stripped.split(":", 1)[1].strip().lstrip("v")
                return f"ruff=={revision}"
    return "ruff==0.17.6"


def load_payload() -> dict[str, object]:
    try:
        loaded = json.load(sys.stdin)
    except json.JSONDecodeError:
        return {}
    if isinstance(loaded, dict):
        return loaded
    return {}


def emit(payload: dict[str, str]) -> None:
    sys.stdout.write(json.dumps(payload))
    sys.stdout.write("\n")


# Vendor skill trees installed by agent-skills; not this repo's application code.
_VENDOR_SKILL_PREFIXES = (
    (".agents",),
    (".claude", "skills"),
    (".cursor", "skills"),
    (".windsurf", "skills"),
)


def is_project_python(path: Path) -> bool:
    resolved = path.resolve()
    if resolved.suffix != ".py" or not resolved.is_file():
        return False
    try:
        relative = resolved.relative_to(ROOT)
    except ValueError:
        return False
    if ".venv" in relative.parts or "site-packages" in relative.parts:
        return False
    parts = relative.parts
    return not any(parts[: len(prefix)] == prefix for prefix in _VENDOR_SKILL_PREFIXES)


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    # argv is the uvx/git binaries plus repo paths, never a shell string.
    return subprocess.run(  # noqa: S603
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def changed_python_files() -> list[Path]:
    git = executable("git")
    if git is None:
        return []
    result = run([git, "status", "--porcelain", "-uall"])
    if result.returncode != 0:
        return []
    files: list[Path] = []
    for line in result.stdout.splitlines():
        if len(line) < 4:
            continue
        path_text = line[3:]
        if " -> " in path_text:
            path_text = path_text.split(" -> ", 1)[1]
        candidate = (ROOT / path_text).resolve()
        if is_project_python(candidate):
            files.append(candidate)
    return files


def apply_ruff(paths: list[Path]) -> str:
    if not paths:
        return ""
    uvx = executable("uvx")
    if uvx is None:
        return "uvx is not on PATH, so Ruff did not run."
    package = ruff_package()
    as_text = [str(path) for path in paths]
    run([uvx, package, "check", "--fix", *as_text])
    run([uvx, package, "format", *as_text])
    left = run([uvx, package, "check", "--output-format", "concise", *as_text])
    if left.returncode == 0:
        return ""
    detail = (left.stdout or left.stderr or "ruff check failed").strip()
    if len(detail) > MAX_DETAIL:
        return detail[:MAX_DETAIL] + "\n…"
    return detail


def main() -> int:
    payload = load_payload()
    event = str(payload.get("hook_event_name") or "")
    if event == "stop":
        detail = apply_ruff(changed_python_files())
        if detail:
            emit(
                {
                    "followup_message": (
                        "Ruff already applied the fixes it can. These "
                        "violations are still in the Python diff and need a "
                        "code change:\n" + detail
                    )
                }
            )
        else:
            emit({})
        return 0

    raw_path = payload.get("file_path")
    path = Path(raw_path) if isinstance(raw_path, str) else Path()
    if not is_project_python(path):
        emit({})
        return 0
    detail = apply_ruff([path.resolve()])
    if detail:
        emit(
            {
                "additional_context": (
                    f"Ruff already formatted {path.name} and applied safe "
                    "fixes. These violations still need a code change:\n" + detail
                )
            }
        )
    else:
        emit({})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
