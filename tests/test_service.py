"""Cycle 3: Tests for PaymentService, monkeypatching, and external isolation.

Lead Test Engineer: Student C
Lead Implementation Engineer: Student A
"""

from unittest.mock import Mock

import pytest
import requests
from campuspay.exceptions import (
    InsufficientFundsError,
    MissingApiKeyError,
    NotificationFailedError,
)
from campuspay.service import PaymentService


# A dummy HTTP response class to simulate requests.post responses in unit tests
class DummyResponse:
    def __init__(self, status_code: int = 200, json_data: dict = None):
        self.status_code = status_code
        self._json_data = json_data or {"status": "ok"}

    def json(self):
        return self._json_data


# ==============================================================================
# Task 3.1: Environment Variable Mocking with monkeypatch
# ==============================================================================

def test_notification_missing_api_key_raises(monkeypatch, empty_repo):
    """Verify that MissingApiKeyError is raised when CAMPUSPAY_API_KEY is not set."""
    monkeypatch.delenv("CAMPUSPAY_API_KEY", raising=False)
    service = PaymentService(empty_repo)

    with pytest.raises(MissingApiKeyError):
        service.send_payment_notification("alice.epita", 1000, "Coffee")


# ==============================================================================
# Task 3.2: HTTP Network Mocking with monkeypatch.setattr
# ==============================================================================

def test_notification_success_mocked(monkeypatch, empty_repo):
    """Verify successful notification delivery when requests.post returns HTTP 200.

    This test never reaches the real Internet: requests.post is replaced in memory.
    """
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_key_123")
    calls = []

    def fake_post(url, headers, json, timeout):
        calls.append(url)
        assert "Bearer test_secret_key_123" in headers.get("Authorization", "")
        assert json["student_id"] == "alice.epita"
        assert json["amount_cents"] == 1500
        assert timeout == 5.0
        return DummyResponse(status_code=200)

    monkeypatch.setattr(requests, "post", fake_post)
    service = PaymentService(empty_repo)

    result = service.send_payment_notification("alice.epita", 1500, "Cafeteria lunch")

    assert result is True
    assert calls == [PaymentService.DEFAULT_NOTIFICATION_URL]  # fake called exactly once


def test_notification_network_failure_handled(monkeypatch, empty_repo):
    """Verify that network outages (ConnectionError) raise NotificationFailedError cleanly."""
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")

    def fake_failing_post(url, headers, json, timeout):
        raise requests.exceptions.ConnectionError("DNS failure: host unreachable")

    monkeypatch.setattr(requests, "post", fake_failing_post)
    service = PaymentService(empty_repo)

    with pytest.raises(NotificationFailedError, match="unreachable"):
        service.send_payment_notification("alice.epita", 1500, "Cafeteria lunch")


def test_notification_http_500_raises(monkeypatch, empty_repo):
    """Verify that external HTTP server error responses raise NotificationFailedError."""
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")
    monkeypatch.setattr(requests, "post", lambda *a, **k: DummyResponse(status_code=500))
    service = PaymentService(empty_repo)

    with pytest.raises(NotificationFailedError, match="500"):
        service.send_payment_notification("alice.epita", 500, "Coffee")


# ==============================================================================
# Task 3.3: End-to-End Orchestration: pay_with_discount
# ==============================================================================

def test_pay_with_discount_success(monkeypatch, funded_repo):
    """Alice ('boursier') buys a 10.00€ book, gets 20% off, is charged 800 cents."""
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")
    sent = []

    def fake_post(url, headers, json, timeout):
        sent.append(json)
        return DummyResponse(status_code=200)

    monkeypatch.setattr(requests, "post", fake_post)
    service = PaymentService(funded_repo)

    charged = service.pay_with_discount("alice.epita", 1000, "Algorithms Book")

    assert charged == 800
    assert funded_repo.get_wallet("alice.epita").balance_cents == 4200
    assert len(sent) == 1 and sent[0]["amount_cents"] == 800  # notification sent


def test_pay_with_discount_insufficient_funds_raises(monkeypatch, funded_repo):
    """Bob (2000 cents) tries to buy a 50.00€ item: InsufficientFundsError, no deduction."""
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")
    service = PaymentService(funded_repo)

    with pytest.raises(InsufficientFundsError):
        service.pay_with_discount("bob.epita", 5000, "Computer monitor")

    assert funded_repo.get_wallet("bob.epita").balance_cents == 2000


def test_pay_with_discount_notification_failure_rolls_back(monkeypatch, funded_repo):
    """If the notification gateway fails, the payment is rolled back (balance unchanged)."""
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_key")
    monkeypatch.setattr(requests, "post", lambda *a, **k: DummyResponse(status_code=503))
    service = PaymentService(funded_repo)

    with pytest.raises(NotificationFailedError):
        service.pay_with_discount("alice.epita", 1000, "Algorithms Book")

    assert funded_repo.get_wallet("alice.epita").balance_cents == 5000


def test_pay_with_discount_empty_api_key_rolls_back(monkeypatch, funded_repo):
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "")
    post = Mock(return_value=DummyResponse())
    monkeypatch.setattr(requests, "post", post)
    service = PaymentService(funded_repo)

    with pytest.raises(MissingApiKeyError, match="CAMPUSPAY_API_KEY not configured"):
        service.pay_with_discount("alice.epita", 1000, "Algorithms Book")

    assert funded_repo.get_wallet("alice.epita").balance_cents == 5000
    post.assert_not_called()
