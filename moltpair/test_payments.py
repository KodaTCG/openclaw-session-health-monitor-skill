#!/usr/bin/env python3
"""
Test payment system functionality.
"""

import sys
from app import payment
from app.database import get_db

def test_subscription_status():
    """Test subscription status checking."""
    print("Testing subscription status...")
    
    # Get first agent
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, display_name, tier FROM agents LIMIT 1")
    agent = cursor.fetchone()
    conn.close()
    
    if not agent:
        print("❌ No agents found in database")
        return False
    
    agent_id = agent[0]
    print(f"Testing with agent: {agent[1]} (ID: {agent_id})")
    
    # Check status
    status = payment.check_subscription_status(agent_id)
    print(f"✓ Subscription status: {status}")
    
    return True

def test_session_counting():
    """Test session counting."""
    print("\nTesting session counting...")
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM agents LIMIT 1")
    agent = cursor.fetchone()
    conn.close()
    
    if not agent:
        print("❌ No agents found")
        return False
    
    agent_id = agent[0]
    count = payment.get_session_count_this_month(agent_id)
    print(f"✓ Sessions this month: {count}")
    
    return True

def test_session_gating():
    """Test session creation limits."""
    print("\nTesting session gating...")
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, tier FROM agents LIMIT 1")
    agent = cursor.fetchone()
    conn.close()
    
    if not agent:
        print("❌ No agents found")
        return False
    
    agent_id, tier = agent[0], agent[1]
    can_create, reason = payment.can_create_session(agent_id)
    
    print(f"✓ Tier: {tier}")
    print(f"✓ Can create session: {can_create}")
    if reason:
        print(f"  Reason: {reason}")
    
    return True

def test_payment_config():
    """Test payment configuration."""
    print("\nTesting payment configuration...")
    
    print(f"✓ Payment address: {payment.PAYMENT_ADDRESS}")
    print(f"✓ USDC contract: {payment.USDC_CONTRACT_BASE}")
    print(f"✓ Subscription amount: {payment.SUBSCRIPTION_AMOUNT} USDC")
    print(f"✓ Subscription duration: {payment.SUBSCRIPTION_DAYS} days")
    
    return True

def test_database_schema():
    """Verify database has required fields."""
    print("\nTesting database schema...")
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Check agents table
    cursor.execute("PRAGMA table_info(agents)")
    columns = {col[1] for col in cursor.fetchall()}
    
    required_fields = {'tier', 'wallet_address', 'subscription_expires'}
    missing = required_fields - columns
    
    if missing:
        print(f"❌ Missing fields in agents table: {missing}")
        conn.close()
        return False
    
    print("✓ Agents table has all required fields")
    
    # Check payments table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='payments'")
    if not cursor.fetchone():
        print("❌ Payments table not found")
        conn.close()
        return False
    
    print("✓ Payments table exists")
    
    conn.close()
    return True

def main():
    """Run all tests."""
    print("=" * 50)
    print("MoltPair Payment System Tests")
    print("=" * 50)
    
    tests = [
        test_database_schema,
        test_payment_config,
        test_subscription_status,
        test_session_counting,
        test_session_gating,
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Test failed with error: {e}")
            results.append(False)
    
    print("\n" + "=" * 50)
    passed = sum(results)
    total = len(results)
    print(f"Tests passed: {passed}/{total}")
    print("=" * 50)
    
    if passed == total:
        print("\n✅ All tests passed! Payment system ready.")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Check output above.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
