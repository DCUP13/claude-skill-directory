# App Store Server API - Complete Reference

## Overview

REST API for managing customer transactions, subscriptions, and in-app purchases from your server.

**Production:** `https://api.storekit.itunes.apple.com`
**Sandbox:** `https://api.storekit-sandbox.itunes.apple.com`

## Endpoints

### Get Transaction History

```
GET /inApps/v1/history/{transactionId}
```

Returns complete purchase history for a customer.

**Path Parameters:**
- `transactionId` (required) - Any transaction ID for the customer

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `revision` | string | Pagination token from previous response |
| `sort` | enum | `ASCENDING` or `DESCENDING` by purchase date |
| `productType` | enum | `AUTO_RENEWABLE`, `NON_RENEWABLE`, `CONSUMABLE`, `NON_CONSUMABLE` |
| `productId` | string | Filter by product identifier |
| `subscriptionGroupIdentifier` | string | Filter by subscription group |
| `inAppOwnershipType` | enum | `FAMILY_SHARED` or `PURCHASED` |
| `startDate` | number | Start timestamp (milliseconds) |
| `endDate` | number | End timestamp (milliseconds) |
| `revoked` | boolean | Include revoked transactions |

**Response:**
```json
{
  "revision": "eyJwbGFjZV...",
  "hasMore": true,
  "bundleId": "com.example.app",
  "appAppleId": 123456789,
  "environment": "Production",
  "signedTransactions": [
    "eyJhbGciOiJFUzI1NiIsIng1YyI6Wy..."
  ]
}
```

---

### Get All Subscription Statuses

```
GET /inApps/v1/subscriptions/{transactionId}
```

Returns current status of all auto-renewable subscriptions.

**Path Parameters:**
- `transactionId` (required) - Any transaction ID for the customer

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `status` | enum[] | Filter by status: `1` (active), `2` (expired), `3` (billing retry), `4` (grace period), `5` (revoked) |

**Response:**
```json
{
  "environment": "Production",
  "bundleId": "com.example.app",
  "appAppleId": 123456789,
  "data": [
    {
      "subscriptionGroupIdentifier": "12345678",
      "lastTransactions": [
        {
          "originalTransactionId": "1000000123456789",
          "status": 1,
          "signedTransactionInfo": "eyJhbGciOiJFUzI1NiIsIng1YyI6Wy...",
          "signedRenewalInfo": "eyJhbGciOiJFUzI1NiIsIng1YyI6Wy..."
        }
      ]
    }
  ]
}
```

**Status Values:**
| Value | Description |
|-------|-------------|
| 1 | Active (subscription is in billing retry, in grace period, or has auto-renew on) |
| 2 | Expired (subscription expired and not in retry/grace period) |
| 3 | Billing retry period |
| 4 | Billing grace period |
| 5 | Revoked (refunded or Family Sharing revoked) |

---

### Get Transaction Info

```
GET /inApps/v1/transactions/{transactionId}
```

Returns details of a specific transaction.

**Response:**
```json
{
  "signedTransactionInfo": "eyJhbGciOiJFUzI1NiIsIng1YyI6Wy..."
}
```

---

### Get Refund History

```
GET /inApps/v2/refund/lookup/{transactionId}
```

Returns refund history for a customer.

**Query Parameters:**
- `revision` - Pagination token

**Response:**
```json
{
  "revision": "eyJwbGFjZV...",
  "hasMore": false,
  "signedTransactions": [
    "eyJhbGciOiJFUzI1NiIsIng1YyI6Wy..."
  ]
}
```

---

### Look Up Order ID

```
POST /inApps/v1/lookup/{orderId}
```

Find transactions by App Store order ID.

**Path Parameters:**
- `orderId` (required) - The order ID from email receipt

**Response:**
```json
{
  "status": 0,
  "signedTransactions": [
    "eyJhbGciOiJFUzI1NiIsIng1YyI6Wy..."
  ]
}
```

**Status Values:**
| Value | Description |
|-------|-------------|
| 0 | Valid order |
| 1 | Order ID not found |

---

### Send Consumption Information

```
PUT /inApps/v1/transactions/consumption/{transactionId}
```

Send consumption data for consumable IAPs (affects refund decisions).

**Request Body:**
```json
{
  "customerConsented": true,
  "consumptionStatus": 0,
  "platform": 1,
  "sampleContentProvided": false,
  "deliveryStatus": 0,
  "appAccountToken": "user-uuid",
  "accountTenure": 3,
  "playTime": 2,
  "lifetimeDollarsPurchased": 3,
  "lifetimeDollarsRefunded": 0,
  "userStatus": 1,
  "refundPreference": 0
}
```

**Field Values:**

`consumptionStatus`:
| Value | Description |
|-------|-------------|
| 0 | Undeclared |
| 1 | Not consumed |
| 2 | Partially consumed |
| 3 | Fully consumed |

`platform`:
| Value | Description |
|-------|-------------|
| 0 | Undeclared |
| 1 | Apple |
| 2 | Non-Apple |

`deliveryStatus`:
| Value | Description |
|-------|-------------|
| 0 | Delivered |
| 1 | Did not deliver (quality issue) |
| 2 | Did not deliver (server outage) |
| 3 | Did not deliver (in-game currency issue) |
| 4 | Did not deliver (other) |

`accountTenure`:
| Value | Description |
|-------|-------------|
| 0 | Undeclared |
| 1 | 0-3 days |
| 2 | 4-10 days |
| 3 | 11-30 days |
| 4 | 31-90 days |
| 5 | 91-180 days |
| 6 | 181-365 days |
| 7 | Over 365 days |

`playTime`:
| Value | Description |
|-------|-------------|
| 0 | Undeclared |
| 1 | 0-5 minutes |
| 2 | 5-60 minutes |
| 3 | 1-6 hours |
| 4 | 6-24 hours |
| 5 | 1-4 days |
| 6 | 4-16 days |
| 7 | Over 16 days |

`lifetimeDollarsPurchased`:
| Value | Description |
|-------|-------------|
| 0 | Undeclared |
| 1 | $0 |
| 2 | $1-$49.99 |
| 3 | $50-$99.99 |
| 4 | $100-$499.99 |
| 5 | $500-$999.99 |
| 6 | $1000-$1999.99 |
| 7 | $2000+ |

---

### Request Test Notification

```
POST /inApps/v1/notifications/test
```

Trigger a test notification to verify your server endpoint.

**Response:**
```json
{
  "testNotificationToken": "abc123..."
}
```

---

### Get Notification History

```
POST /inApps/v1/notifications/history
```

Get history of notifications sent to your server.

**Request Body:**
```json
{
  "paginationToken": "optional-token",
  "startDate": 1679529600000,
  "endDate": 1679616000000,
  "notificationType": "DID_RENEW",
  "notificationSubtype": "BILLING_RECOVERY",
  "transactionId": "1000000123456789",
  "onlyFailures": false
}
```

---

### Extend Subscription Renewal Date

```
PUT /inApps/v1/subscriptions/extend/{originalTransactionId}
```

Extend a customer's subscription renewal date.

**Request Body:**
```json
{
  "extendByDays": 7,
  "extendReasonCode": 0,
  "requestIdentifier": "unique-request-id"
}
```

**extendReasonCode:**
| Value | Description |
|-------|-------------|
| 0 | Undeclared |
| 1 | Customer satisfaction |
| 2 | Other |
| 3 | Service issue or outage |

---

### Extend Subscription for All Active Subscribers

```
POST /inApps/v1/subscriptions/extend/mass
```

Mass extend subscriptions for a product.

**Request Body:**
```json
{
  "extendByDays": 7,
  "extendReasonCode": 3,
  "requestIdentifier": "unique-request-id",
  "storefrontCountryCodes": ["USA", "CAN"],
  "productId": "com.example.subscription.monthly"
}
```

---

## Decoded Transaction Info

When you decode `signedTransactionInfo`:

```json
{
  "transactionId": "1000000123456789",
  "originalTransactionId": "1000000123456789",
  "webOrderLineItemId": "1000000123456789",
  "bundleId": "com.example.app",
  "productId": "com.example.subscription.monthly",
  "subscriptionGroupIdentifier": "12345678",
  "purchaseDate": 1679529600000,
  "originalPurchaseDate": 1679529600000,
  "expiresDate": 1682208000000,
  "quantity": 1,
  "type": "Auto-Renewable Subscription",
  "appAccountToken": "user-uuid",
  "inAppOwnershipType": "PURCHASED",
  "signedDate": 1679529700000,
  "environment": "Production",
  "transactionReason": "PURCHASE",
  "storefront": "USA",
  "storefrontId": "143441",
  "price": 999,
  "currency": "USD"
}
```

## Decoded Renewal Info

When you decode `signedRenewalInfo`:

```json
{
  "originalTransactionId": "1000000123456789",
  "autoRenewProductId": "com.example.subscription.monthly",
  "productId": "com.example.subscription.monthly",
  "autoRenewStatus": 1,
  "renewalPrice": 999,
  "currency": "USD",
  "signedDate": 1679529700000,
  "environment": "Production",
  "expirationIntent": null,
  "gracePeriodExpiresDate": null,
  "isInBillingRetryPeriod": false,
  "offerIdentifier": null,
  "offerType": null,
  "priceIncreaseStatus": null,
  "recentSubscriptionStartDate": 1679529600000
}
```

**autoRenewStatus:**
| Value | Description |
|-------|-------------|
| 0 | Auto-renew is off |
| 1 | Auto-renew is on |

**expirationIntent:**
| Value | Description |
|-------|-------------|
| 1 | Customer canceled |
| 2 | Billing error |
| 3 | Customer did not consent to price increase |
| 4 | Product not available at renewal |
| 5 | Other reason |
