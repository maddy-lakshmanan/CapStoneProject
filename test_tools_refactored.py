#!/usr/bin/env python3
"""
Test suite for refactored mock tools (modular structure).
Verify that all tools work correctly after reorganization.
"""

import sys
from pathlib import Path

# Add parent dir to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from tools import (
    create_loan_documents,
    get_account_balance,
    get_customer_credit_score,
    get_customer_location_data,
    get_customer_profile,
    get_transaction_details,
    get_transaction_history,
    initiate_money_transfer,
    issue_provisional_credit,
    lock_card,
)


def test_data_retrieval_tools():
    """Test all data retrieval tools."""
    print("=" * 70)
    print("TESTING DATA RETRIEVAL TOOLS (Refactored)")
    print("=" * 70)

    # Test 1: get_account_balance
    print("\n[TEST 1] get_account_balance(ACC1001)")
    result = get_account_balance("ACC1001")
    print(f"  Status: {result['status']}")
    print(f"  Balance: ${result['balance']:.2f} {result['currency']}")
    print(f"  Account Status: {result['account_status']}")
    assert result["status"] == "success"

    # Test 2: get_transaction_history
    print("\n[TEST 2] get_transaction_history(ACC1001, days=30)")
    result = get_transaction_history("ACC1001", days=30)
    print(f"  Status: {result['status']}")
    print(f"  Transaction Count: {result['count']}")
    if result["transactions"]:
        print(f"  First Transaction: {result['transactions'][0]['description']}")
    assert result["status"] == "success"

    # Test 3: get_transaction_details
    print("\n[TEST 3] get_transaction_details(TXN0006)")
    result = get_transaction_details("TXN0006")
    print(f"  Status: {result['status']}")
    print(f"  Amount: ${result['amount']:.2f}")
    print(f"  Description: {result['description']}")
    print(f"  Risk Flags: {result['risk_flags']}")
    assert result["status"] == "success"
    assert "PENDING_TRANSACTION" in result["risk_flags"]

    # Test 4: get_customer_profile
    print("\n[TEST 4] get_customer_profile(CUST001)")
    result = get_customer_profile("CUST001")
    print(f"  Status: {result['status']}")
    print(f"  Name: {result['name']}")
    print(f"  Email: {result['email']}")
    assert result["status"] == "success"

    # Test 5: get_customer_credit_score
    print("\n[TEST 5] get_customer_credit_score(CUST002)")
    result = get_customer_credit_score("CUST002")
    print(f"  Status: {result['status']}")
    print(f"  Score: {result['score']}")
    print(f"  Category: {result['category']}")
    assert result["status"] == "success"
    assert result["category"] == "Very Poor"

    # Test 6: get_customer_location_data
    print("\n[TEST 6] get_customer_location_data(CUST001)")
    result = get_customer_location_data("CUST001")
    print(f"  Status: {result['status']}")
    print(f"  Location Count: {result['count']}")
    print(f"  Anomalies: {result['anomalies_detected']}")
    assert result["status"] == "success"

    print("\n✓ All data retrieval tools passed!")


def test_action_tools():
    """Test all action tools."""
    print("\n" + "=" * 70)
    print("TESTING ACTION TOOLS (Refactored)")
    print("=" * 70)

    # Test 7: lock_card
    print("\n[TEST 7] lock_card(CARD0001, 'Testing')")
    result = lock_card("CARD0001", "Testing")
    print(f"  Status: {result['status']}")
    print(f"  Message: {result['message']}")
    print(f"  Card Last Four: {result['last_four']}")
    assert result["status"] == "success"

    # Test 8: issue_provisional_credit
    print("\n[TEST 8] issue_provisional_credit(ACC1001, 250.00)")
    result = issue_provisional_credit("ACC1001", 250.00)
    print(f"  Status: {result['status']}")
    print(f"  Credit ID: {result['credit_id']}")
    print(f"  New Balance: ${result['new_balance']:.2f}")
    assert result["status"] == "success"
    assert result["new_balance"] > 0

    # Test 9: initiate_money_transfer
    print("\n[TEST 9] initiate_money_transfer(ACC1001, ACC2001, 100.00)")
    result = initiate_money_transfer("ACC1001", "ACC2001", 100.00)
    print(f"  Status: {result['status']}")
    print(f"  Transfer ID: {result['transfer_id']}")
    print(f"  From New Balance: ${result['from_new_balance']:.2f}")
    assert result["status"] == "success"

    # Test 10: create_loan_documents
    print("\n[TEST 10] create_loan_documents(CUST001, terms)")
    terms = {
        "amount": 25000,
        "term_months": 60,
        "interest_rate": 4.5,
        "purpose": "Home Improvement",
    }
    result = create_loan_documents("CUST001", terms)
    print(f"  Status: {result['status']}")
    print(f"  Document ID: {result['document_id']}")
    print(f"  Monthly Payment: ${result['loan_terms']['monthly_payment']:.2f}")
    assert result["status"] == "success"

    print("\n✓ All action tools passed!")


def test_error_cases():
    """Test error handling."""
    print("\n" + "=" * 70)
    print("TESTING ERROR HANDLING (Refactored)")
    print("=" * 70)

    # Test: Account not found
    print("\n[ERROR TEST 1] get_account_balance(INVALID)")
    result = get_account_balance("INVALID")
    print(f"  Status: {result['status']}")
    print(f"  Message: {result['message']}")
    assert result["status"] == "error"

    # Test: Insufficient funds
    print("\n[ERROR TEST 2] initiate_money_transfer(ACC2001, ACC1001, 100000.00)")
    result = initiate_money_transfer("ACC2001", "ACC1001", 100000.00)
    print(f"  Status: {result['status']}")
    print(f"  Message: {result['message']}")
    assert result["status"] == "error"

    print("\n✓ Error handling works correctly!")


def test_imports():
    """Test that all tools can be imported from the package."""
    print("\n" + "=" * 70)
    print("TESTING PACKAGE IMPORTS")
    print("=" * 70)

    from tools import (
        DataLoader,
        calculate_monthly_payment,
        categorize_credit_score,
        create_loan_documents,
        detect_location_anomalies,
        get_account_balance,
        get_customer_credit_score,
        get_customer_location_data,
        get_customer_profile,
        get_transaction_details,
        get_transaction_history,
        identify_risk_flags,
        initiate_money_transfer,
        issue_provisional_credit,
        lock_card,
    )

    print("\n✓ All imports successful:")
    print("  - 6 Data retrieval tools")
    print("  - 4 Action tools")
    print("  - DataLoader utility")
    print("  - 4 Helper functions")


if __name__ == "__main__":
    try:
        test_imports()
        test_data_retrieval_tools()
        test_action_tools()
        test_error_cases()
        print("\n" + "=" * 70)
        print("✓✓✓ ALL TESTS PASSED (REFACTORED TOOLS) ✓✓✓")
        print("=" * 70)
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
