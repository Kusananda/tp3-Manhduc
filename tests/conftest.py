"""Shared PyTest fixtures for the CampusPay test suite.

Author / Owner: Student B (Cycle 2 Lead)
"""

import pytest
from campuspay.wallet import Wallet
from campuspay.repository import WalletRepository


@pytest.fixture
def empty_repo():
    """Provides a fresh, empty WalletRepository for each test function.

    Setup (before yield): create a brand-new repository.
    Test runs while the fixture is suspended at `yield`.
    Teardown (after yield): clear every wallet so no state leaks into the next test.
    """
    repo = WalletRepository()
    yield repo
    repo.clear()


@pytest.fixture
def funded_repo(empty_repo):
    """Provides a repository pre-populated with two test wallets.

    Accounts:
        - "alice.epita" : 5000 cents (50.00€), profile="boursier"
        - "bob.epita"   : 2000 cents (20.00€), profile="standard"
    """
    alice = Wallet(student_id="alice.epita", balance_cents=5000, profile="boursier")
    bob = Wallet(student_id="bob.epita", balance_cents=2000, profile="standard")
    empty_repo.add_wallet(alice)
    empty_repo.add_wallet(bob)
    yield empty_repo
