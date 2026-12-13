# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from tests.support.exception_repr_sites import sites_writing_a_repr


def test_no_session_record_site_writes_a_repr() -> None:
    offenders = sites_writing_a_repr(["session/session_prompt_producer.py", "session/skills.py"])
    assert not offenders, offenders
