# Copyright 2026 Adobe. All rights reserved.
# This file is licensed to you under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License. You may obtain a copy
# of the License at http://www.apache.org/licenses/LICENSE-2.0

# Unless required by applicable law or agreed to in writing, software distributed under
# the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR REPRESENTATIONS
# OF ANY KIND, either express or implied. See the License for the specific language
# governing permissions and limitations under the License.

from __future__ import annotations

import pytest

from pconfigs import Pin, Pinned, pconfig, pdefaults, pproperty


@pconfig
class Base:
    mode: str
    count: int


pdefaults += Base(mode="train", count=1)


@pconfig
class Derived(Base):
    mode: Pinned[str]


pdefaults += Derived(mode=Pin("eval"))


@pconfig
class Computed(Base):
    mode: Pinned[str]

    @pproperty
    def mode(self) -> str:
        return "computed"


pdefaults += Computed(mode=Pinned)


base = Base(count=3)
assert Derived(base).mode == "eval"
assert Derived(base).count == 3
assert Computed(base).mode == "computed"
assert Computed(base).count == 3
assert Derived(base, mode=Pin("custom")).mode == "custom"
assert Derived(Derived(mode=Pin("custom"))).mode == "custom"
with pytest.raises(ValueError, match="Cannot set a pinned field"):
    Derived(base, mode="invalid")

print("Copying from a base config respects pinned defaults.")
