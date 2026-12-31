# App Store Server Notifications V2 - Complete Reference

## Overview

Real-time webhooks for subscription and transaction events.

## Setup

1. Navigate to **App Store Connect > App > App Information**
2. Enter your server URL in **App Store Server Notifications**
3. Select **Version 2**
4. Optionally configure separate URLs for sandbox/production

## Payload Structure

All notifications arrive as POST requests:

```json
{
  "signedPayload": "eyJhbGciOiJFUzI1NiIsIng1YyI6Wy..."
}
```

## Decoded Payload

```json
{
  "notificationType": "DID_RENEW",
  "subtype": "BILLING_RECOVERY",
  "notificationUUID": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "data": {
    "appAppleId": 123456789,
    "bundleId": "com.example.app",
    "bundleVersion": "1.2.3",
    "environment": "Production",
    "signedTransactionInfo": "eyJhbGciOiJFUzI1NiIsIng1YyI6Wy...",
    "signedRenewalInfo": "eyJhbGciOiJFUzI1NiIsIng1YyI6Wy..."
  },
  "version": "2.0",
  "signedDate": 1679529600000
}
```

## Notification Types

### SUBSCRIBED

New subscription purchased.

**Subtypes:**
| Subtype | Description |
|---------|-------------|
| `INITIAL_BUY` | First-time subscription purchase |
| `RESUBSCRIBE` | Resubscription after expiration |

---

### DID_RENEW

Subscription successfully renewed.

**Subtypes:**
| Subtype | Description |
|---------|-------------|
| (none) | Normal renewal |
| `BILLING_RECOVERY` | Recovered after billing retry |

---

### DID_FAIL_TO_RENEW

Subscription failed to renew.

**Subtypes:**
| Subtype | Description |
|---------|-------------|
| `GRACE_PERIOD` | In grace period, still has access |
| (none) | In billing retry period |

---

### EXPIRED

Subscription expired.

**Subtypes:**
| Subtype | Description |
|---------|-------------|
| `VOLUNTARY` | Customer canceled |
| `BILLING_RETRY` | Failed after billing retry |
| `PRICE_INCREASE` | Customer declined price increase |
| `PRODUCT_NOT_FOR_SALE` | Product no longer available |

---

### DID_CHANGE_RENEWAL_STATUS

Auto-renewal status changed.

**Subtypes:**
| Subtype | Description |
|---------|-------------|
| `AUTO_RENEW_ENABLED` | Customer re-enabled auto-renew |
| `AUTO_RENEW_DISABLED` | Customer disabled auto-renew |

---

### DID_CHANGE_RENEWAL_PREF

Customer changed subscription plan.

**Subtypes:**
| Subtype | Description |
|---------|-------------|
| `UPGRADE` | Upgraded to higher tier (immediate) |
| `DOWNGRADE` | Downgraded to lower tier (at renewal) |

---

### OFFER_REDEEMED

Promotional or offer code redeemed.

**Subtypes:**
| Subtype | Description |
|---------|-------------|
| `INITIAL_BUY` | New subscription with offer |
| `RESUBSCRIBE` | Resubscription with offer |
| `UPGRADE` | Upgrade with offer |
| `DOWNGRADE` | Downgrade with offer |

---

### GRACE_PERIOD_EXPIRED

Billing grace period ended without payment.

(No subtypes)

---

### PRICE_INCREASE

Price increase notification.

**Subtypes:**
| Subtype | Description |
|---------|-------------|
| `PENDING` | Waiting for customer consent |
| `ACCEPTED` | Customer accepted increase |

---

### REFUND

Transaction refunded.

(No subtypes)

---

### REFUND_DECLINED

Refund request declined by Apple.

(No subtypes)

---

### REFUND_REVERSED

Previously granted refund was reversed.

(No subtypes)

---

### CONSUMPTION_REQUEST

Apple requests consumption data for refund evaluation.

(No subtypes)

**Action Required:** Send consumption data via PUT `/inApps/v1/transactions/consumption/{transactionId}` within 12 hours.

---

### REVOKE

Access revoked (Family Sharing removed or refund).

(No subtypes)

---

### RENEWAL_EXTENDED

Subscription renewal date was extended.

(No subtypes)

---

### RENEWAL_EXTENSION

Mass extension notification.

(No subtypes)

---

### EXTERNAL_PURCHASE_TOKEN

External purchase token generated.

(No subtypes)

---

### ONE_TIME_CHARGE

Non-subscription purchase (consumable, non-consumable, non-renewing).

(No subtypes)

---

### TEST

Test notification from Apple.

(No subtypes)

---

## Webhook Handler Implementation

### Node.js with Express

```javascript
const express = require('express');
const { SignedDataVerifier } = require('@apple/app-store-server-library');
const fs = require('fs');

const app = express();
app.use(express.json());

// Load Apple Root CA certificate
const appleRootCert = fs.readFileSync('./AppleRootCA-G3.cer');

const verifier = new SignedDataVerifier(
  [appleRootCert],
  true,  // enableOnlineChecks
  'Production',  // environment
  'com.example.app',  // bundleId
  123456789  // appAppleId
);

app.post('/webhooks/apple', async (req, res) => {
  try {
    const { signedPayload } = req.body;

    if (!signedPayload) {
      console.error('Missing signedPayload');
      return res.status(400).send();
    }

    // Verify and decode notification
    const notification = await verifier.verifyAndDecodeNotification(signedPayload);

    console.log('Notification received:', {
      type: notification.notificationType,
      subtype: notification.subtype,
      uuid: notification.notificationUUID
    });

    // Handle based on type
    await handleNotification(notification);

    // Always respond 200 to acknowledge receipt
    res.status(200).send();

  } catch (error) {
    console.error('Webhook error:', error);
    // Still respond 200 to prevent retries for invalid payloads
    res.status(200).send();
  }
});

async function handleNotification(notification) {
  const { notificationType, subtype, data } = notification;

  // Decode transaction info
  const transaction = await verifier.verifyAndDecodeTransaction(
    data.signedTransactionInfo
  );

  switch (notificationType) {
    case 'SUBSCRIBED':
      if (subtype === 'INITIAL_BUY') {
        await handleNewSubscription(transaction);
      } else if (subtype === 'RESUBSCRIBE') {
        await handleResubscription(transaction);
      }
      break;

    case 'DID_RENEW':
      await handleRenewal(transaction, subtype === 'BILLING_RECOVERY');
      break;

    case 'DID_FAIL_TO_RENEW':
      await handleFailedRenewal(transaction, subtype === 'GRACE_PERIOD');
      break;

    case 'EXPIRED':
      await handleExpiration(transaction, subtype);
      break;

    case 'DID_CHANGE_RENEWAL_STATUS':
      await handleRenewalStatusChange(transaction, subtype === 'AUTO_RENEW_ENABLED');
      break;

    case 'DID_CHANGE_RENEWAL_PREF':
      await handlePlanChange(transaction, data.signedRenewalInfo, subtype);
      break;

    case 'REFUND':
      await handleRefund(transaction);
      break;

    case 'CONSUMPTION_REQUEST':
      await handleConsumptionRequest(transaction);
      break;

    case 'REVOKE':
      await handleRevocation(transaction);
      break;

    default:
      console.log('Unhandled notification type:', notificationType);
  }
}

// Handler implementations
async function handleNewSubscription(transaction) {
  const userId = transaction.appAccountToken;
  const productId = transaction.productId;
  const expiresDate = new Date(transaction.expiresDate);

  // Grant premium access
  await db.users.update(userId, {
    subscriptionStatus: 'active',
    subscriptionProductId: productId,
    subscriptionExpiresAt: expiresDate,
    originalTransactionId: transaction.originalTransactionId
  });

  console.log(`New subscription: ${userId} -> ${productId}`);
}

async function handleRenewal(transaction, wasBillingRecovery) {
  const userId = transaction.appAccountToken;
  const expiresDate = new Date(transaction.expiresDate);

  await db.users.update(userId, {
    subscriptionStatus: 'active',
    subscriptionExpiresAt: expiresDate,
    billingIssue: false
  });

  if (wasBillingRecovery) {
    console.log(`Billing recovered for: ${userId}`);
  }
}

async function handleFailedRenewal(transaction, inGracePeriod) {
  const userId = transaction.appAccountToken;

  await db.users.update(userId, {
    subscriptionStatus: inGracePeriod ? 'grace_period' : 'billing_retry',
    billingIssue: true
  });

  // Send email to user about billing issue
  await sendBillingIssueEmail(userId);
}

async function handleExpiration(transaction, reason) {
  const userId = transaction.appAccountToken;

  await db.users.update(userId, {
    subscriptionStatus: 'expired',
    expirationReason: reason
  });

  // Revoke premium access
  await revokePremiumAccess(userId);
}

async function handleRefund(transaction) {
  const userId = transaction.appAccountToken;

  await db.users.update(userId, {
    subscriptionStatus: 'refunded'
  });

  // Revoke access and log for audit
  await revokePremiumAccess(userId);
  await auditLog.record('refund', transaction);
}

async function handleConsumptionRequest(transaction) {
  // Respond within 12 hours with consumption data
  const userId = transaction.appAccountToken;
  const user = await db.users.find(userId);

  const consumptionData = {
    customerConsented: true,
    consumptionStatus: determineConsumptionStatus(user),
    platform: 1,  // Apple
    deliveryStatus: 0,  // Delivered
    appAccountToken: userId,
    accountTenure: calculateAccountTenure(user.createdAt),
    playTime: calculatePlayTime(user),
    lifetimeDollarsPurchased: calculateLifetimePurchases(user),
    lifetimeDollarsRefunded: calculateLifetimeRefunds(user),
    userStatus: 1  // Active
  };

  await sendConsumptionInfo(transaction.transactionId, consumptionData);
}

app.listen(3000);
```

### Python with Flask

```python
from flask import Flask, request
from appstoreserverlibrary.signed_data_verifier import SignedDataVerifier
from appstoreserverlibrary.models.environment import Environment

app = Flask(__name__)

verifier = SignedDataVerifier(
    root_certificates=[open('AppleRootCA-G3.cer', 'rb').read()],
    enable_online_checks=True,
    environment=Environment.PRODUCTION,
    bundle_id='com.example.app',
    app_apple_id=123456789
)

@app.route('/webhooks/apple', methods=['POST'])
def apple_webhook():
    try:
        signed_payload = request.json.get('signedPayload')

        if not signed_payload:
            return '', 400

        notification = verifier.verify_and_decode_notification(signed_payload)

        handle_notification(notification)

        return '', 200

    except Exception as e:
        print(f'Webhook error: {e}')
        return '', 200

def handle_notification(notification):
    notification_type = notification.notification_type
    subtype = notification.subtype

    transaction = verifier.verify_and_decode_transaction(
        notification.data.signed_transaction_info
    )

    if notification_type == 'SUBSCRIBED':
        handle_subscribed(transaction, subtype)
    elif notification_type == 'DID_RENEW':
        handle_renewal(transaction, subtype)
    elif notification_type == 'EXPIRED':
        handle_expiration(transaction, subtype)
    elif notification_type == 'REFUND':
        handle_refund(transaction)
    # ... handle other types

if __name__ == '__main__':
    app.run(port=3000)
```

## Best Practices

1. **Always respond 200** - Even for errors, to prevent Apple from retrying
2. **Process async** - Queue notifications for background processing
3. **Verify signatures** - Always validate `signedPayload`
4. **Log everything** - Keep audit trail of all notifications
5. **Handle idempotently** - Same notification may arrive multiple times
6. **Use notification UUID** - For deduplication
7. **Respond within 12 hours** - For CONSUMPTION_REQUEST
8. **Test with sandbox** - Before going to production
