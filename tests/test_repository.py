"""Cycle 2: Tests for WalletRepository and atomic transaction guarantees.

Lead Test Engineer: Student B
Lead Implementation Engineer: Student C
"""

import pytest
from campuspay.exceptions import (
    AccountNotFoundError,
    DuplicateAccountError,
    InsufficientFundsError,
)
from campuspay.wallet import Wallet


# ==============================================================================
# Task 2.1: Basic Persistence Tests
# ==============================================================================

def test_add_and_get_wallet(empty_repo):
    """Verify storing and retrieving a wallet from the repository."""
    w1 = Wallet("test.student", 3000, "standard")
    empty_repo.add_wallet(w1)

    retrieved = empty_repo.get_wallet("test.student")

    assert retrieved.balance_cents == 3000
    assert retrieved.profile == "standard"
    assert empty_repo.count() == 1


def test_add_duplicate_wallet_raises(empty_repo):
    """Verify that adding two wallets with the same student_id raises DuplicateAccountError."""
    empty_repo.add_wallet(Wallet("dup.student", 1000))

    with pytest.raises(DuplicateAccountError):
        empty_repo.add_wallet(Wallet("dup.student", 2000))

    # The original wallet must not be overwritten
    assert empty_repo.get_wallet("dup.student").balance_cents == 1000
    assert empty_repo.count() == 1


def test_get_nonexistent_wallet_raises(empty_repo):
    """Verify that querying an unknown student_id raises AccountNotFoundError."""
    with pytest.raises(AccountNotFoundError):
        empty_repo.get_wallet("unknown.student")


# ==============================================================================
# Task 2.2: Transfer & Transaction Integrity Tests
# ==============================================================================

def test_transfer_success(funded_repo):
    """Verify that a valid transfer moves money from sender to receiver accurately."""
    funded_repo.transfer("alice.epita", "bob.epita", 1500)

    assert funded_repo.get_wallet("alice.epita").balance_cents == 3500
    assert funded_repo.get_wallet("bob.epita").balance_cents == 3500


def test_transfer_entire_sender_balance(funded_repo):
    funded_repo.transfer("bob.epita", "alice.epita", 2000)

    assert funded_repo.get_wallet("bob.epita").balance_cents == 0
    assert funded_repo.get_wallet("alice.epita").balance_cents == 7000


def test_transfer_insufficient_funds_leaves_balances_untouched(funded_repo):
    """Verify ATOMICITY: when the sender lacks funds, InsufficientFundsError is raised
    AND both accounts keep their exact original balance.
    """
    with pytest.raises(InsufficientFundsError):
        funded_repo.transfer("bob.epita", "alice.epita", 9999)

    assert funded_repo.get_wallet("bob.epita").balance_cents == 2000
    assert funded_repo.get_wallet("alice.epita").balance_cents == 5000


@pytest.mark.parametrize("amount", [-500, 0])
def test_transfer_negative_amount_raises(funded_repo, amount):
    """Verify that transferring a negative or zero amount raises ValueError."""
    with pytest.raises(ValueError, match="positive"):
        funded_repo.transfer("alice.epita", "bob.epita", amount)


def test_transfer_to_self_raises(funded_repo):
    """Verify that transferring to the exact same account raises ValueError."""
    with pytest.raises(ValueError, match="same"):
        funded_repo.transfer("alice.epita", "alice.epita", 500)


@pytest.mark.parametrize(
    "from_id, to_id",
    [
        ("ghost.user", "alice.epita"),  # unknown sender
        ("alice.epita", "ghost.user"),  # unknown receiver
    ],
)
def test_transfer_unknown_account_raises(funded_repo, from_id, to_id):
    """Verify that transferring from or to an unregistered account raises AccountNotFoundError."""
    with pytest.raises(AccountNotFoundError):
        funded_repo.transfer(from_id, to_id, 500)

    # No money moved
    assert funded_repo.get_wallet("alice.epita").balance_cents == 5000
