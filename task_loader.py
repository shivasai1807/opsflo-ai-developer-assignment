"""Loads the two task folders side by side.

Both folders have their own config.py and main.py. A plain import would mix
them up, so each task is imported with only its own folder on the path.
"""

import importlib
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent / "opsflo-ai-developer-assignment"
TASK_1_DIR = PROJECT_DIR / "task-1-maintenance-agent"
TASK_4_DIR = PROJECT_DIR / "task-4-rag-assistant"


def load_task(folder, module_names):
    """Import modules from one task folder and return them by name."""
    local_names = {file.stem for file in folder.glob("*.py")}
    hidden = {name: sys.modules.pop(name) for name in local_names & set(sys.modules)}

    sys.path.insert(0, str(folder))
    importlib.invalidate_caches()
    try:
        return {name: importlib.import_module(name) for name in module_names}
    finally:
        sys.path.remove(str(folder))
        for name in local_names:
            sys.modules.pop(name, None)
        sys.modules.update(hidden)
