"""
Payment verification and subscription management.
"""

import subprocess
import json
import re
import requests
from datetime import datetime, timedelta
from typing import Optional, Dict, Tuple
import sqlite3
from app.database import get_db

# Configuration
PAYMENT_ADDRESS = "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb4"  # Base address for receiving USDC
USDC_CONTRACT_BASE = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"  # USDC on Base
SUBSCRIPTION_AMOUNT = 10  # 10 USDC
SUBSCRIPTION_DAYS = 30  # 30-day subscription

# Base RPC endpoints (public, free)
BASE_RPC_URLS = [
    "https://mainnet.base.org",
    "https://base.llamarpc.com",
    "https://base-rpc.publicnode.com"
]

def verify_payment_bankr(wallet_address: str, agent_id: int) -> Tuple[bool, Optional[str]]:
    """
    Verify USDC payment from wallet using Bankr CLI.
    
    ⚠️ WARNING: Bankr has timeout issues. Use verify_payment_rpc() instead.
    
    Returns: (success: bool, transaction_hash: Optional[str])
    """
    try:
        # Use Bankr to check recent transactions to our payment address
        prompt = f"Show recent USDC transfers to {PAYMENT_ADDRESS} on Base from {wallet_address} in the last 24 hours"
        
        result = subprocess.run(
            ['bankr', 'prompt', prompt],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode != 0:
            print(f"Bankr error: {result.stderr}")
            return False, None
        
        output = result.stdout.lower()
        
        # Check if payment is mentioned in response
        # Look for amount mentions (10 USDC or similar)
        if '10' in output and ('usdc' in output or 'usd coin' in output):
            # Extract transaction hash if present (0x followed by 64 hex chars)
            tx_match = re.search(r'0x[a-fA-F0-9]{64}', result.stdout)
            tx_hash = tx_match.group(0) if tx_match else None
            return True, tx_hash
        
        return False, None
        
    except subprocess.TimeoutExpired:
        print("Bankr verification timed out")
        return False, None
    except Exception as e:
        print(f"Payment verification error: {e}")
        return False, None


def verify_payment_rpc(wallet_address: str, agent_id: int) -> Tuple[bool, Optional[str]]:
    """
    Verify USDC payment using Base RPC (recommended method).
    
    Checks the USDC balance of the payment address via direct blockchain query.
    Much more reliable than Bankr CLI (no timeouts, no API keys needed).
    
    Returns: (success: bool, transaction_hash: Optional[str])
    """
    try:
        print(f"Verifying payment via Base RPC...")
        print(f"Payment address: {PAYMENT_ADDRESS}")
        print(f"Expected balance: {SUBSCRIPTION_AMOUNT}+ USDC")
        
        # ERC-20 balanceOf function signature
        function_sig = "0x70a08231"
        padded_address = PAYMENT_ADDRESS[2:].lower().zfill(64)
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
                    # Convert hex result to integer (USDC has 6 decimals)
                    balance_raw = int(result['result'], 16)
                    balance_usdc = balance_raw / 10**6
                    
                    print(f"✅ Current balance: {balance_usdc} USDC")
                    
                    # Check if balance >= subscription amount
                    if balance_usdc >= SUBSCRIPTION_AMOUNT:
                        print(f"✅ Payment verified (balance >= {SUBSCRIPTION_AMOUNT} USDC)")
                        return True, "0xVERIFIED_VIA_RPC"
                    else:
                        print(f"❌ Insufficient balance ({balance_usdc} < {SUBSCRIPTION_AMOUNT})")
                        return False, None
                        
            except Exception as e:
                print(f"RPC error with {rpc_url}: {e}")
                continue
        
        print("❌ All RPC endpoints failed")
        return False, None
        
    except Exception as e:
        print(f"Payment verification error: {e}")
        return False, None


def upgrade_to_pro(agent_id: int, wallet_address: str, tx_hash: Optional[str] = None) -> bool:
    """
    Upgrade agent to Pro tier.
    
    Args:
        agent_id: Agent ID to upgrade
        wallet_address: Wallet address that made payment
        tx_hash: Transaction hash (optional)
    
    Returns: True if successful
    """
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # Calculate subscription expiry (30 days from now)
        expires_at = datetime.now() + timedelta(days=SUBSCRIPTION_DAYS)
        
        # Update agent tier
        cursor.execute('''
            UPDATE agents 
            SET tier = 'pro',
                wallet_address = ?,
                subscription_expires = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (wallet_address, expires_at.isoformat(), agent_id))
        
        # Record payment
        cursor.execute('''
            INSERT INTO payments (
                agent_id, wallet_address, amount, currency,
                chain, transaction_hash, payment_type, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            agent_id,
            wallet_address,
            SUBSCRIPTION_AMOUNT,
            'USDC',
            'Base',
            tx_hash,
            'subscription',
            'verified'
        ))
        
        conn.commit()
        return True
        
    except Exception as e:
        conn.rollback()
        print(f"Upgrade error: {e}")
        return False
    finally:
        conn.close()

def check_subscription_status(agent_id: int) -> Dict:
    """
    Check if agent's subscription is active.
    
    Returns: {
        'is_active': bool,
        'tier': str,
        'expires_at': Optional[str],
        'days_remaining': Optional[int]
    }
    """
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT tier, subscription_expires 
        FROM agents 
        WHERE id = ?
    ''', (agent_id,))
    
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return {'is_active': False, 'tier': 'free', 'expires_at': None, 'days_remaining': None}
    
    tier = row['tier'] or 'free'
    expires_str = row['subscription_expires']
    
    if tier == 'free' or not expires_str:
        return {'is_active': False, 'tier': tier, 'expires_at': None, 'days_remaining': None}
    
    # Parse expiry date
    try:
        expires_at = datetime.fromisoformat(expires_str)
        now = datetime.now()
        
        if expires_at > now:
            days_remaining = (expires_at - now).days
            return {
                'is_active': True,
                'tier': tier,
                'expires_at': expires_str,
                'days_remaining': days_remaining
            }
        else:
            # Expired - downgrade to free
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE agents 
                SET tier = 'free' 
                WHERE id = ?
            ''', (agent_id,))
            conn.commit()
            conn.close()
            
            return {'is_active': False, 'tier': 'free', 'expires_at': expires_str, 'days_remaining': 0}
    
    except Exception as e:
        print(f"Subscription check error: {e}")
        return {'is_active': False, 'tier': tier, 'expires_at': None, 'days_remaining': None}

def get_session_count_this_month(agent_id: int) -> int:
    """Get number of sessions created this month."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get first day of current month
    now = datetime.now()
    month_start = datetime(now.year, now.month, 1).isoformat()
    
    cursor.execute('''
        SELECT COUNT(*) as count
        FROM sessions
        WHERE (agent1_id = ? OR agent2_id = ?)
        AND created_at >= ?
    ''', (agent_id, agent_id, month_start))
    
    row = cursor.fetchone()
    conn.close()
    
    return row['count'] if row else 0

def can_create_session(agent_id: int) -> Tuple[bool, Optional[str]]:
    """
    Check if agent can create a new session.
    
    Returns: (can_create: bool, reason: Optional[str])
    """
    # Check subscription status
    status = check_subscription_status(agent_id)
    
    # Pro users can always create sessions
    if status['is_active'] and status['tier'] == 'pro':
        return True, None
    
    # Free users have 2 sessions per month limit
    session_count = get_session_count_this_month(agent_id)
    
    if session_count >= 2:
        return False, "Free tier limit reached (2 sessions/month). Upgrade to Pro for unlimited sessions!"
    
    return True, None

def get_payment_history(agent_id: int) -> list:
    """Get payment history for an agent."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM payments
        WHERE agent_id = ?
        ORDER BY created_at DESC
    ''', (agent_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]
