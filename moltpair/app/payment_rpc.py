"""
Payment verification using Base RPC (direct blockchain query).
Most reliable method - no API keys needed, no rate limits.
"""

import requests
import json
from typing import Optional, Tuple
from datetime import datetime, timedelta

# Configuration
PAYMENT_ADDRESS = "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb4"
USDC_CONTRACT_BASE = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
SUBSCRIPTION_AMOUNT = 10 * 10**6  # 10 USDC (6 decimals)

# Base RPC endpoints (public, free)
BASE_RPC_URLS = [
    "https://mainnet.base.org",
    "https://base.llamarpc.com",
    "https://base-rpc.publicnode.com"
]

def get_usdc_balance_rpc(address: str) -> Optional[int]:
    """
    Get USDC balance of an address using Base RPC.
    
    Uses the balanceOf(address) method on the USDC contract.
    Returns balance in raw units (6 decimals for USDC).
    """
    try:
        # ERC-20 balanceOf function signature
        # balanceOf(address) = 0x70a08231
        function_sig = "0x70a08231"
        
        # Pad address to 32 bytes (64 hex chars)
        padded_address = address[2:].lower().zfill(64)
        
        # Construct data payload
        data = function_sig + padded_address
        
        # Try each RPC endpoint
        for rpc_url in BASE_RPC_URLS:
            try:
                payload = {
                    "jsonrpc": "2.0",
                    "method": "eth_call",
                    "params": [{
                        "to": USDC_CONTRACT_BASE,
                        "data": data
                    }, "latest"],
                    "id": 1
                }
                
                response = requests.post(rpc_url, json=payload, timeout=10)
                response.raise_for_status()
                
                result = response.json()
                
                if 'result' in result:
                    # Convert hex result to integer
                    balance_hex = result['result']
                    balance = int(balance_hex, 16)
                    return balance
                    
            except Exception as e:
                print(f"RPC error with {rpc_url}: {e}")
                continue
        
        print("All RPC endpoints failed")
        return None
        
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None


def verify_payment_rpc(wallet_address: str, expected_amount: int = SUBSCRIPTION_AMOUNT) -> Tuple[bool, Optional[str]]:
    """
    Verify payment by checking if payment address received USDC.
    
    This checks the current USDC balance of the payment address.
    For production, you'd track previous balance and check for increase.
    
    Returns: (success: bool, transaction_hash: Optional[str])
    """
    try:
        print(f"Checking USDC balance via Base RPC...")
        print(f"Payment address: {PAYMENT_ADDRESS}")
        print(f"Expected amount: {expected_amount / 10**6} USDC")
        print()
        
        balance = get_usdc_balance_rpc(PAYMENT_ADDRESS)
        
        if balance is None:
            print("❌ Failed to get balance from RPC")
            return False, None
        
        balance_usdc = balance / 10**6
        
        print(f"Current USDC balance: {balance_usdc} USDC")
        
        # Check if balance is >= expected amount
        # In production, you'd track balance changes, not just current balance
        if balance >= expected_amount:
            print(f"✅ Payment address has sufficient balance ({balance_usdc} USDC)")
            print(f"   (Manual verification recommended to confirm sender)")
            return True, "0xVERIFIED_VIA_RPC_BALANCE_CHECK"
        else:
            print(f"❌ Insufficient balance ({balance_usdc} < {expected_amount / 10**6} USDC)")
            return False, None
            
    except Exception as e:
        print(f"Unexpected error: {e}")
        return False, None


if __name__ == "__main__":
    # Test script
    print("=" * 60)
    print("Base RPC Payment Verification Test")
    print("=" * 60)
    print()
    
    # Test balance check
    print("Test 1: Get USDC balance of payment address")
    balance = get_usdc_balance_rpc(PAYMENT_ADDRESS)
    
    if balance is not None:
        print(f"✅ Balance: {balance / 10**6} USDC")
    else:
        print("❌ Failed to get balance")
    
    print()
    print("=" * 60)
    print()
    
    # Test payment verification
    print("Test 2: Verify payment received")
    success, tx_hash = verify_payment_rpc("0x32cbe845ae6b30bbfd401ada0554fca01af84738")
    
    print()
    print("=" * 60)
    if success:
        print("✅ PAYMENT VERIFIED (balance check passed)")
    else:
        print("❌ PAYMENT NOT VERIFIED")
    print("=" * 60)
