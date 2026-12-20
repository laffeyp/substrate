---
id: 026
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 026 — the rate limit is tested from outside

## scope

`tests/substrate_language_models/test_rate_limit.py` reads no private member of `SemaphorePool`, and its waits are replaced through `monkeypatch` in each test.

## prerequisites

- 014 (moves the test)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_language_models/test_rate_limit.py`
- `src/substrate_language_models/rate_limit.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- No test goes.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_language_models/test_rate_limit.py`

### Edits

Line numbers are those of the file at `de6c351f`; card 014 changes only the name of the package in it.

Lines 105–128, the whole of `test_wrapper_honours_retry_after_header`. New:

```python
async def test_wrapper_honours_retry_after_header(gates, monkeypatch):
    slept = []

    async def fake_sleep(delay):
        slept.append(delay)

    monkeypatch.setattr("substrate_language_models.rate_limit.asyncio.sleep", fake_sleep)
    inner = _Failing429Responder(retry_after="2")
    quota = ProviderQuota(max_concurrent_per_model=1, max_retries=3)
    wrapper = RateLimitedResponder(inner, key="ollama:rate-hit", quota=quota, gates=gates)

    with pytest.raises(ProviderRateLimitedError):
        await wrapper.respond(ModelRequest(prompt="prompt"))

    assert slept == [2.0, 2.0, 2.0]
    assert inner.attempts == 3
```

Lines 145–197, the whole of `test_semaphore_released_during_retry_sleep_lets_peer_progress`. New:

```python
async def test_a_wait_for_the_provider_frees_the_slot_for_another_call(gates, monkeypatch):
    is_waiting, may_go_on = asyncio.Event(), asyncio.Event()

    async def fake_sleep(_delay):
        is_waiting.set()
        await may_go_on.wait()

    monkeypatch.setattr("substrate_language_models.rate_limit.asyncio.sleep", fake_sleep)
    quota = ProviderQuota(max_concurrent_per_model=1, max_retries=1)
    healthy = _CountingResponder()
    healthy.release()
    busy_call = RateLimitedResponder(
        _Failing429Responder(), key="ollama:shared-slot", quota=quota, gates=gates
    )
    healthy_call = RateLimitedResponder(healthy, key="ollama:shared-slot", quota=quota, gates=gates)

    async def answer_while_the_other_waits():
        await is_waiting.wait()
        try:
            async with asyncio.timeout(5):
                return await healthy_call.respond(ModelRequest(prompt="healthy"))
        finally:
            may_go_on.set()

    failure, reply = await asyncio.gather(
        busy_call.respond(ModelRequest(prompt="failing")),
        answer_while_the_other_waits(),
        return_exceptions=True,
    )

    assert isinstance(failure, ProviderRateLimitedError)
    assert reply.text == "ok"
```

Lines 217–219, the end of `test_semaphore_key_isolation`. Old:

```python
    asyncio.run(_run())
    assert gates._semaphores.keys() == {"ollama:model-a", "ollama:model-b"}
    assert gates._semaphores["ollama:model-a"] is not gates._semaphores["ollama:model-b"]
```

New:

```python
    asyncio.run(_run())
```

Lines 240–241, the end of `test_one_pool_two_wrappers_never_exceed_the_cap`. Old:

```python
    asyncio.run(_run())
    assert list(gates._semaphores) == ["ollama:one-model"]
```

New:

```python
    asyncio.run(_run())
```

Lines 253–254, the end of `test_two_pools_are_independent`. Old:

```python
    asyncio.run(_run())
    assert SemaphorePool()._semaphores == {}
```

New:

```python
    asyncio.run(_run())
```

### Content assertions

- `sh -c '! grep -nE "_semaphores|rl_module|type: ignore" tests/substrate_language_models/test_rate_limit.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001,PLC0415,PT011,F401 tests/substrate_language_models/test_rate_limit.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_language_models/test_rate_limit.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_language_models/test_rate_limit.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 12: `monkeypatch` puts the real `sleep` back, as it does in the two tests at the end of the file.
- 21: each test asks what a caller sees. Two keys run at once, two wrappers of one key share the cap, and two pools give two semaphores.

## done criteria

`SLF001` and `PLC0415` find nothing in the file.

## notes

The four assertions on `_semaphores` said how the pool stores what the same tests show it does. Two calls with two keys are in flight at once in the first; the peak of six calls is the cap in the second; `sem_a is not sem_b` stands in the third.

The test of the freed slot held a made-up clock and a patched method. If the slot were kept during the wait, the healthy call could not go on, its five seconds would pass, and `reply` would be a `TimeoutError`, which has no `text`.

`asyncio.sleep` is replaced in the whole module `asyncio` while a test runs, so the two new tests wait on events and never call it themselves.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
