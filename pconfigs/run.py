# Copyright 2026 Adobe. All rights reserved.
# This file is licensed to you under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License. You may obtain a copy
# of the License at http://www.apache.org/licenses/LICENSE-2.0

# Unless required by applicable law or agreed to in writing, software distributed under
# the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR REPRESENTATIONS
# OF ANY KIND, either express or implied. See the License for the specific language
# governing permissions and limitations under the License.

import importlib.util
import sys
from pathlib import Path

from pconfigs.config_runner import ConfigRunnableRunner
from pconfigs.importing import getmoduleattr


def _resolve_target(target: str) -> str:
    """Load an explicit Python file once and give the runner a dotted attribute."""
    filename, _, attribute = target.rpartition(":")
    if not filename.endswith(".py"):
        # A bare example.py could already mean the attribute py in example.
        if not target.endswith(".py") or Path(target).name == target:
            return target
        filename, attribute = target, "config"

    path = Path(filename).resolve()
    if not path.is_file():
        raise SystemExit(f"Config file not found: {target}")
    if not attribute.isidentifier():
        raise SystemExit(f"Expected a config name after the colon in {target}")

    # Use the normal package name for relative imports and for configs
    # already imported by their package's __init__.py.
    parent = path.parent
    parts = []
    while parent != parent.parent and (parent / "__init__.py").is_file():
        parts.append(parent.name)
        parent = parent.parent
    if parts:
        if path.name != "__init__.py":
            parts.insert(0, path.stem)
        name = ".".join(reversed(parts))
        sys.path.insert(0, str(parent))
        spec = importlib.util.find_spec(name)
        if not spec or not spec.origin or Path(spec.origin).resolve() != path:
            raise SystemExit(f"Cannot resolve {target} as module {name}")
        module = importlib.import_module(name)
    else:
        # A standalone file may share a name with an installed module.
        name = "_pconfigs_run_config"
        spec = importlib.util.spec_from_file_location(name, path)
        if spec is None or spec.loader is None:
            raise SystemExit(f"Cannot load config file: {target}")
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)

    if not hasattr(module, attribute):
        raise SystemExit(f"Config attribute not found: {target}")
    return f"{name}.{attribute}"


class RunnerDispatch:
    def __init__(self):
        sys.argv[1] = _resolve_target(sys.argv[1])
        getmoduleattr(sys.argv[1])

    def main(self):
        retcode = 0
        if ConfigRunnableRunner.valid_argv(sys.argv):
            # ConfigRunnables are runnables that are constructed with a Config object to document how they are run.
            retcode = ConfigRunnableRunner().main()

        exit(retcode)


if __name__ == "__main__":
    RunnerDispatch().main()
