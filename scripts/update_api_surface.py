#!/usr/bin/env python3
"""Record the public API surface (variables, parameter paths, endpoints).

The snapshot is the baseline for ``test_api_surface.py``: a removal must come
with a minor version bump (a breaking change under 0.x SemVer), a policy
documented in ``docs/api/api-versioning.md``.

Run after an intentional breaking change and version bump:

    uv run python scripts/update_api_surface.py
"""

import importlib.util
import json
from pathlib import Path

TEST_MODULE = (
    Path(__file__).resolve().parent.parent
    / "openfisca_morocco"
    / "tests"
    / "test_api_surface.py"
)


def load_test_module():
    spec = importlib.util.spec_from_file_location("test_api_surface", TEST_MODULE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    module = load_test_module()
    surface = module.current_surface()
    module.SNAPSHOT.write_text(json.dumps(surface, indent=1, ensure_ascii=False) + "\n")
    print(
        f"recorded {len(surface['variables'])} variables, "
        f"{len(surface['parameters'])} parameters, "
        f"{len(surface['endpoints'])} endpoints at version {surface['version']}"
    )


if __name__ == "__main__":
    main()
