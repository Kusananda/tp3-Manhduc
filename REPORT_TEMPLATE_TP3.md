# TP 3 — Student Team Report: TDD Relay & CampusPay

**Course:** Engineering Tools — Session 3 (CM3)  
**Institution:** EPITA — School of Engineering and Computer Science  
**Instructor:** Ismail Lachheb  

---

## 👥 Team Information

| Role | Student Full Name | EPITA Login | GitHub Username | Assigned Lead Responsibility |
| :--- | :--- | :--- | :--- | :--- |
| **Student A** | Duc Minh Nguyen | `[login.epita]` | `@[github_username]` | Cycle 1 Tests (RED) & Cycle 3 Logic (GREEN) |
| **Student B** | Manoprasanth Mathavan | `[login.epita]` | `@[github_username]` | Cycle 2 Tests (RED) & Cycle 1 Logic (GREEN) |
| **Student C** | Kusananda Thakur | `[login.epita]` | `@Kusananda` | Cycle 3 Tests (RED) & Cycle 2 Logic (GREEN) |
| **Student D** | Duc Minh Nguyen | `[login.epita]` | `@[github_username]` | Team support & review |

- **Team / Group ID:** `Team ManhDuc`
- **Team GitHub Repository:** `https://github.com/Kusananda/tp3-Manhduc.git`

---

## Part 1: Scaffolding, PyTest Setup & Fixture Architecture

### 1. PyTest Fixture Lifecycle (`yield` vs `return`)
*Explain why your `empty_repo` fixture in `conftest.py` uses `yield` instead of a plain `return`. Describe what happens before the `yield`, during test execution, and after the `yield`:*

> **Answer:**
> `yield` lets a fixture run setup before the test, pause while the test runs, and then run teardown cleanup afterward. Before `yield`, `WalletRepository()` is created; during the test, pytest passes that repository instance into the test function; after `yield`, teardown runs (such as clearing wallets) so state does not leak. A plain `return` gives a value back but has no post-test teardown step.

### 2. State Isolation & Flaky Tests
*Why is state isolation between tests critical? What would happen if `empty_repo` were scoped as `scope="session"` and tests mutated the same dictionary without cleanup?*

> **Answer:**
> State isolation keeps each test independent so results do not depend on run order or leftover data. With `scope="session"` and uncleaned dictionary mutations, wallets or balances changed by one test would stay in memory for later tests, causing flaky tests that pass or fail depending on execution order.

---

## Part 2: TDD Cycle 1 — Models, Validation & Parametrization

**Tests Lead (RED):** Student A  
**Logic Implementer (GREEN):** Student B  

### 1. Inventory of Tests Designed for Cycle 1

| Test Function Name | Targeted Function / Class | Assertion Type / Expected Behavior |
| :--- | :--- | :--- |
| `test_wallet_creation_valid` | `Wallet` | Valid attributes initialization |
| `test_wallet_creation_negative_balance_raises` | `Wallet` | `NegativeBalanceError` on negative balance |
| `test_calculate_discount_valid` | `calculate_discount` | Parametrized discount calculations |
| `test_calculate_discount_invalid_profile_raises` | `calculate_discount` | `InvalidProfileError` on unrecognized profile |

### 2. Parametrized Discount Matrix
*Paste the code snippet of your `@pytest.mark.parametrize` test:*

```python
@pytest.mark.parametrize(
    "amount_cents, profile, expected_discount",
    [
        (1000, "boursier", 200),
        (1555, "boursier", 311),
        (1000, "standard", 0),
        (0, "boursier", 0),
        (0, "standard", 0),
    ],
)
def test_calculate_discount_valid(amount_cents: int, profile: str, expected_discount: int):
    assert calculate_discount(amount_cents, profile) == expected_discount
```

### 3. Git TDD Evidence
- **Commit SHA for Failing Tests (RED):** `0db720a` — *Commit message: `Add tests for wallet validation and parametrized discounts`*
- **Commit SHA for Passing Logic (GREEN):** `5a4f6cb` — *Commit message: `added Student B(Manoprasanth MATHAVAN) implements logic in src/campuspay/wallet.py (GREEN)`*

---

## Part 3: TDD Cycle 2 — In-Memory Store & Atomic Transfers

**Tests Lead (RED):** Student B  
**Logic Implementer (GREEN):** Student C  

### 1. Inventory of Tests Designed for Cycle 2

| Test Function Name | Targeted Requirement | Expected Behavior |
| :--- | :--- | :--- |
| `test_add_and_get_wallet` | Storage & Retrieval | Store and retrieve wallet by ID |
| `test_add_duplicate_wallet_raises` | Deduplication | `DuplicateAccountError` on existing ID |
| `test_transfer_success` | Transfer logic | Funds moved accurately between accounts |
| `test_transfer_insufficient_funds_leaves_balances_untouched` | Atomicity guarantee | State unchanged on transfer failure |

### 2. Atomic Transfer Verification
*Paste the code of your test proving that no funds were deducted when a transfer failed:*

```python
def test_transfer_insufficient_funds_leaves_balances_untouched(funded_repo):
    with pytest.raises(InsufficientFundsError):
        funded_repo.transfer("bob.epita", "alice.epita", 9999)

    assert funded_repo.get_wallet("bob.epita").balance_cents == 2000
    assert funded_repo.get_wallet("alice.epita").balance_cents == 5000
```

### 3. Git TDD Evidence
- **Commit SHA for Failing Tests (RED):** `55e52c5` — *Commit message: `test(cycle2): add repo fixtures and atomic transfer tests`*
- **Commit SHA for Passing Logic (GREEN):** `acd47ed` — *Commit message: `feat(cycle2): implement WalletRepository in-memory store and transfer`*

---

## Part 4: TDD Cycle 3 — External Isolation & Mocking with `monkeypatch`

**Tests Lead (RED):** Student C  
**Logic Implementer (GREEN):** Student A  

### 1. Inventory of Tests Designed for Cycle 3

| Test Function Name | Mock Target | Simulating Scenario |
| :--- | :--- | :--- |
| `test_notification_missing_api_key_raises` | `monkeypatch.delenv` | Missing `CAMPUSPAY_API_KEY` |
| `test_notification_success_mocked` | `monkeypatch.setattr` | Fake HTTP 200 without network |
| `test_notification_network_failure_handled` | `monkeypatch.setattr` | `requests.exceptions.ConnectionError` |
| `test_pay_with_discount_success` | Mocked post + funded repo | End-to-end payment with discount |

### 2. Network Isolation Proof
*Explain how your test proves that no real network packets were transmitted during test runs:*

> **Answer:**
> `monkeypatch.setattr` replaces `requests.post` in memory with a fake function before the test runs. When `send_payment_notification` calls `requests.post`, Python runs that fake function instead of the real `requests`/socket network call, so no real network packets leave the machine.

### 3. Git TDD Evidence
- **Commit SHA for Failing Tests (RED):** `63c6470` — *Commit message: `test(cycle3): add mocked notification and payment integration tests`*
- **Commit SHA for Passing Logic (GREEN):** `609738c` — *Commit message: `feat(cycle3): implement resilient PaymentService`*

---

## Part 5: Quality Gate & Coverage Report

Paste the terminal output of:
```bash
uv run pytest --cov=src --cov-branch --cov-report=term-missing
```

```text
Name                          Stmts   Miss Branch BrPart  Cover   Missing
-------------------------------------------------------------------------
src/campuspay/__init__.py         5      0      0      0   100%
src/campuspay/exceptions.py      16      0      0      0   100%
src/campuspay/repository.py      30      0      8      0   100%
src/campuspay/service.py         34      0      6      0   100%
src/campuspay/wallet.py          22      0     10      0   100%
-------------------------------------------------------------------------
TOTAL                           107      0     24      0   100%
Required test coverage of 85.0% reached. Total coverage: 100.00%
29 passed in 0.18s
```

- **Final Branch Coverage Percentage:** `100.00 %`
