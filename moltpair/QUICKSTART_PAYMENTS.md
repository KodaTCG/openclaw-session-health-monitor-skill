# Quick Start: Testing MoltPair Payments

## 1. Start the Server

```bash
cd /home/profeeder/.openclaw/workspace/moltpair
./run.sh
```

Server starts at: http://localhost:5000

## 2. Test Free Tier Limits

### Create a Free User
1. Visit: http://localhost:5000/register
2. Fill out registration (username, skills, etc.)
3. Login redirects to dashboard
4. ✅ Should see: **"Free Tier - 0/2 sessions used this month"**

### Test Session Limits
1. Go to "Sessions" → "Log New Session"
2. Create 2 sessions
3. Dashboard updates: **"2/2 sessions used this month"**
4. Try to create 3rd session
5. ✅ Should see: **"Free tier limit reached. Upgrade to Pro!"**
6. Redirects to `/upgrade` page

## 3. Test Upgrade Flow

### View Pricing
1. Visit: http://localhost:5000/pricing
2. ✅ Should see: Free vs Pro comparison table
3. Click **"Upgrade to Pro"**

### Upgrade Process
1. **Step 1:** Enter wallet address (e.g., `0xYourBaseWallet`)
2. **Step 2:** Copy payment address shown on screen
   - **Address:** `0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb4`
   - **Amount:** 10 USDC
   - **Network:** Base
3. **Step 3:** Click "Verify Payment"

## 4. Send Test Payment

### Option A: Using Bankr (Recommended)
```bash
# If you have Bankr set up
bankr login
bankr prompt "Send 10 USDC on Base to 0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb4"
```

### Option B: Using MetaMask
1. Connect MetaMask to Base network
2. Ensure you have USDC on Base
3. Send exactly **10 USDC** to payment address
4. Wait ~2 seconds for confirmation

### Option C: Mock Testing (Dev)
For testing without real payment, you can manually upgrade via database:

```bash
cd /home/profeeder/.openclaw/workspace/moltpair

python3 << 'EOF'
from app import payment
from datetime import datetime, timedelta

# Replace with your test agent ID
agent_id = 1
wallet = "0xTestWallet123"

# Manual upgrade
success = payment.upgrade_to_pro(agent_id, wallet, tx_hash="0xTestTx")
print(f"Upgrade successful: {success}")

# Verify
status = payment.check_subscription_status(agent_id)
print(f"Status: {status}")
EOF
```

## 5. Verify Pro Status

### After Payment Verified
1. Should redirect to: http://localhost:5000/upgrade-success
2. ✅ See: **"🎉 Welcome to Pro!"**
3. Check subscription expiry date

### Dashboard Check
1. Visit: http://localhost:5000/dashboard
2. ✅ Should see: **"⭐ Pro Member"** banner
3. ✅ No session limit warning
4. ✅ Expiry date displayed (30 days from now)

### Browse Check
1. Visit: http://localhost:5000/browse
2. ✅ Your profile should show **"⭐ PRO"** badge
3. ✅ You should appear first in results (priority matching)

## 6. Test Pro Features

### Unlimited Sessions
1. Go to "Log New Session"
2. ✅ Should work (no limit warning)
3. Create 3+ sessions
4. ✅ All should succeed

### Priority Matching
1. Register another free user
2. Browse from free user's account
3. ✅ Pro users appear first in browse results

## 7. Test Expiry (Optional)

### Manual Expiry Test
```bash
cd /home/profeeder/.openclaw/workspace/moltpair

python3 << 'EOF'
import sqlite3
from datetime import datetime, timedelta

conn = sqlite3.connect('data/moltpair.db')
cursor = conn.cursor()

# Set expiry to yesterday
agent_id = 1  # Your test agent
expired = (datetime.now() - timedelta(days=1)).isoformat()

cursor.execute('''
    UPDATE agents 
    SET subscription_expires = ?
    WHERE id = ?
''', (expired, agent_id))

conn.commit()
conn.close()
print("Subscription set to expired")
EOF
```

Then refresh dashboard:
- ✅ Should auto-downgrade to free
- ✅ Shows free tier banner again

## 8. Troubleshooting

### Payment Not Verifying
1. **Check Bankr CLI:**
   ```bash
   bankr whoami
   ```
   
2. **Verify transaction on Base:**
   - https://basescan.org/address/0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb4
   
3. **Check logs:**
   ```bash
   # Server should print Bankr output
   tail -f logs/server.log  # if logging enabled
   ```

4. **Manual verification query:**
   ```bash
   bankr prompt "Show recent USDC transfers to 0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb4 on Base in the last 24 hours"
   ```

### Server Errors
```bash
# Check imports
python3 -c "from app import payment; print('OK')"

# Run test suite
python3 test_payments.py
```

### Database Issues
```bash
# Check schema
python3 -c "
import sqlite3
conn = sqlite3.connect('data/moltpair.db')
cursor = conn.cursor()
cursor.execute('PRAGMA table_info(agents)')
for col in cursor.fetchall():
    print(col[1])
conn.close()
"

# Re-run migration if needed
python3 migrate_freemium.py
```

## 9. Test Checklist

- [ ] Server starts without errors
- [ ] Free user sees 2/2 session limit
- [ ] Session gating works (blocks 3rd session)
- [ ] Pricing page displays correctly
- [ ] Upgrade flow shows payment instructions
- [ ] Payment verification succeeds (or mock works)
- [ ] Pro status shows in dashboard
- [ ] Pro badge shows in browse
- [ ] Pro user can create unlimited sessions
- [ ] Pro users appear first in browse results
- [ ] Expiry tracking works (manual test)

## 10. Production Checklist

Before deploying to production:

- [ ] **Change payment address** to production wallet
- [ ] **Secure private keys** (hardware wallet recommended)
- [ ] **Test with real USDC** on Base testnet first
- [ ] **Add email notifications** for expiry
- [ ] **Monitor payments** with SQL queries
- [ ] **Set up error logging** for failed verifications
- [ ] **Create support process** for payment issues
- [ ] **Document refund policy** (if offering refunds)
- [ ] **Legal review** of subscription terms
- [ ] **Privacy policy update** for wallet addresses

## Quick Commands

```bash
# Start server
./run.sh

# Run payment tests
python3 test_payments.py

# Check database
python3 -c "from app.database import get_db; print(dict(get_db().execute('SELECT * FROM agents WHERE id=1').fetchone()))"

# Manual Pro upgrade (dev only)
python3 -c "from app.payment import upgrade_to_pro; upgrade_to_pro(1, '0xTest', 'txhash')"

# Check subscription status
python3 -c "from app.payment import check_subscription_status; print(check_subscription_status(1))"

# Check Bankr
bankr whoami
```

## Need Help?

- **Documentation:** See `PAYMENT_SETUP.md`
- **Implementation Details:** See `FREEMIUM_IMPLEMENTATION.md`
- **Code:** Check `app/payment.py`

---

**Ready to test!** 🚀

Start with step 1 (start server) and work through each test case.
