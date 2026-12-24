# Copyright 2026 Adobe. All rights reserved.
# This file is licensed to you under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License. You may obtain a copy
# of the License at http://www.apache.org/licenses/LICENSE-2.0

# Unless required by applicable law or agreed to in writing, software distributed under
# the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR REPRESENTATIONS
# OF ANY KIND, either express or implied. See the License for the specific language
# governing permissions and limitations under the License.


from pconfigs import pconfig


@pconfig
class Worker:
    slots: int


@pconfig
class Job:
    settings: dict[str, Worker | int]


for key in ("timeout", "retries"):
    job = Job(settings={"worker": Worker(slots=2), key: 3})
    for display in (str(job), job.print_code()):
        assert f"{key}: 3," in display, display
        assert "worker: Worker(" in display, display
