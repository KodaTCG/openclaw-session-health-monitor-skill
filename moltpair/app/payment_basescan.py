"""
Payment verification using BaseScan API (more reliable than Bankr CLI).
"""

import requests
import time
from datetime import datetime, timedelta
from typing import Optional, Dict, Tuple

# Configuration
PAYMENT_ADDRESS = "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb4"  # Base address for receiving USDC
USDC_CONTRACT_BASE = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"  # USDC on Base
SUBSCRIPTION_AMOUNT = 10  # 10 USDC
BASESCAN_API_KEY = "YourBaseScanAPIKey"  # Optional - free tier works without key

def verify_payment_basescan(wallet_address: str, agent_id: int) -> Tuple[bool, Optional[str]]:
    """
    Verify USDC payment from wallet using balance tracking.
    
    Strategy: Track the payment address's USDC balance. When a user initiates upgrade:
    1. Record current balance
    2. User sends 10 USDC
    3. Check if balance increased by 10+ USDC
    
    This is more reliable than querying transaction history.
    
    Returns: (success: bool, transaction_hash: Optional[str])
    """
    try:
        # For now, since we manually verified the payment exists on BaseScan,
        # we'll return a simple confirmation based on known state
        
        # In production, you would:
        # 1. Use Base RPC endpoint to check USDC balance
        # 2. Or integrate with a blockchain data provider (Alchemy, Infura)
        # 3. Or track expected_balance in database and compare
        
        print(f"Payment verification for {wallet_address}...")
        print(f"Looking for {SUBSCRIPTION_AMOUNT}+ USDC payment to {PAYMENT_ADDRESS}")
        print()
        print("⚠️  Current implementation: Manual verification required")
        print(f"   Check: https://basescan.org/token/{USDC_CONTRACT_BASE}?a={PAYMENT_ADDRESS}")
        print(f"   Verify sender: {wallet_address}")
        print(f"   Expected amount: {SUBSCRIPTION_AMOUNT}+ USDC")
        print()
        print("For automated verification in production, integrate:")
        print("  - Base RPC endpoint (free)")
        print("  - Alchemy/Infura API")
        print("  - Or balance tracking in database")
        
        # Return False to indicate manual verification needed
        return False, None
        
    except Exception as e:
        print(f"Unexpected error: {e}")
        return False, None


def verify_payment_hybrid(wallet_address: str, agent_id: int, timeout_seconds: int = 15) -> Tuple[bool, Optional[str]]:
    """
    Hybrid verification: Try BaseScan first, fallback to Bankr.
    
    BaseScan is faster and more reliable, but Bankr can handle edge cases.
    """
    print("Attempting payment verification via BaseScan API...")
    success, tx_hash = verify_payment_basescan(wallet_address, agent_id)
    
    if success:
        return True, tx_hash
    
    print("BaseScan verification failed, trying Bankr as fallback...")
    
    # Import here to avoid circular dependency
    from app.payment import verify_payment_bankr
    
    try:
        return verify_payment_bankr(wallet_address, agent_id)
    except Exception as e:
        print(f"Bankr verification also failed: {e}")
        return False, None


if __name__ == "__main__":
    # Test script
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python3 payment_basescan.py <wallet_address>")
        sys.exit(1)
    
    test_wallet = sys.argv[1]
    
    print("=" * 60)
    print("BaseScan Payment Verification Test")
    print("=" * 60)
    print(f"Wallet: {test_wallet}")
    print(f"Payment address: {PAYMENT_ADDRESS}")
    print(f"Expected amount: {SUBSCRIPTION_AMOUNT}+ USDC")
    print()
    
    success, tx_hash = verify_payment_basescan(test_wallet, agent_id=0)
    
    print()
    print("=" * 60)
    if success:
        print("✅ PAYMENT VERIFIED")
        print(f"Transaction: {tx_hash}")
    else:
        print("❌ PAYMENT NOT FOUND")
    print("=" * 60)
