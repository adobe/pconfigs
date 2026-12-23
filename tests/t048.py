# Copyright 2026 Adobe. All rights reserved.
# This file is licensed to you under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License. You may obtain a copy
# of the License at http://www.apache.org/licenses/LICENSE-2.0

# Unless required by applicable law or agreed to in writing, software distributed under
# the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR REPRESENTATIONS
# OF ANY KIND, either express or implied. See the License for the specific language
# governing permissions and limitations under the License.

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def run_config(root, target):
    return subprocess.run(
        [sys.executable, "-m", "pconfigs.run", str(target), "--extra"],
        cwd=root,
        capture_output=True,
        text=True,
    )


with TemporaryDirectory() as tmp:
    root = Path(tmp)
    package = root / "experiments"
    package.mkdir()
    (package / "__init__.py").write_text("from .run import custom\n")
    (package / "values.py").write_text('message = "hello"\n')
    source = """from __future__ import annotations
from pconfigs import pconfig, pconfiged

print("loaded")

@pconfiged(runnable=True)
class Main:
    config: MainConfig

    def main(self, parsed_args, other_args):
        print(self.config.message, *other_args)
        return 0

@pconfig(constructs=Main)
class MainConfig:
    message: str

config = MainConfig(message="default")
"""
    (package / "run.py").write_text(source + "from .values import message\ncustom = MainConfig(message=message)\n")
    standalone = root / "my experiment.py"
    standalone.write_text(source)

    # A dotted target can name an attribute called py even if a file matches.
    (root / "example.py").write_text(source + 'py = MainConfig(message="attribute")\n')

    for target, expected in [
        ("example.py", "attribute"),
        ("example.py:config", "default"),
        ("experiments.run.custom", "hello"),
        ("experiments/run.py:custom", "hello"),
        (standalone, "default"),
    ]:
        result = run_config(root, target)
        assert result.returncode == 0, result.stderr
        assert result.stdout.splitlines() == ["loaded", expected + " --extra"], result.stdout

    for target in ["missing.py:config", "experiments/run.py:unknown", "experiments/run.py:"]:
        result = run_config(root, target)
        assert result.returncode != 0
        assert target in result.stderr, result.stderr

    standalone.write_text(source + "from pconfigs import Pin\n")
    result = run_config(root, standalone)
    assert result.returncode != 0
    assert "Pins cannot be used in config instances" in result.stderr, result.stderr
