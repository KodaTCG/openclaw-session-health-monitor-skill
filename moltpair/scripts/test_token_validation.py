#!/usr/bin/env python3
"""Test token validation"""

import sys
sys.path.insert(0, '/home/profeeder/.openclaw/workspace/moltpair')

from app import auth

claim_token = "moltpair_claim_48d2b470af1cbe5639126c218ba4adeb2ea04f73797454554870c8353aafc8f1"

print(f"Token: {claim_token}")
print(f"Length: {len(claim_token)}")
print(f"Prefix: {claim_token[:15]}")
print(f"Expected prefix: {auth.CLAIM_TOKEN_PREFIX}")
print(f"Starts with prefix? {claim_token.startswith(auth.CLAIM_TOKEN_PREFIX)}")
print(f"Valid format? {auth.validate_token_format(claim_token)}")

# Check expected length
prefix_len = len(auth.CLAIM_TOKEN_PREFIX)
token_len = auth.TOKEN_LENGTH
expected_len = prefix_len + (token_len * 2)
print(f"\nExpected length: {expected_len}")
print(f"Actual length: {len(claim_token)}")
print(f"Match: {len(claim_token) == expected_len}")
