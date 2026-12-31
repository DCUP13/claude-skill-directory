# Sign in with Apple REST API - Complete Reference

## Overview

Server-side API for validating Apple ID authentication.

**Base URL:** `https://appleid.apple.com`

## Endpoints

### Generate and Validate Tokens

```
POST /auth/token
Content-Type: application/x-www-form-urlencoded
```

**Request Parameters:**
| Parameter | Required | Description |
|-----------|----------|-------------|
| `client_id` | Yes | Your app's bundle ID or Services ID |
| `client_secret` | Yes | JWT signed with your private key |
| `code` | Conditional | Authorization code (for `authorization_code` grant) |
| `grant_type` | Yes | `authorization_code` or `refresh_token` |
| `redirect_uri` | Conditional | Redirect URI (for web flow) |
| `refresh_token` | Conditional | Refresh token (for `refresh_token` grant) |

**Response:**
```json
{
  "access_token": "a1b2c3d4e5f6...",
  "token_type": "Bearer",
  "expires_in": 3600,
  "refresh_token": "r1a2b3c4d5e6...",
  "id_token": "eyJraWQiOiJXNldjT0..."
}
```

---

### Revoke Tokens

```
POST /auth/revoke
Content-Type: application/x-www-form-urlencoded
```

**Required** when users delete their account (App Store guideline).

**Request Parameters:**
| Parameter | Required | Description |
|-----------|----------|-------------|
| `client_id` | Yes | Your app's bundle ID |
| `client_secret` | Yes | JWT signed with your private key |
| `token` | Yes | Access token or refresh token to revoke |
| `token_type_hint` | No | `access_token` or `refresh_token` |

---

### Get Authentication Keys (JWKS)

```
GET /auth/keys
```

Returns JSON Web Key Set for validating identity tokens.

**Response:**
```json
{
  "keys": [
    {
      "kty": "RSA",
      "kid": "W6WcOKB",
      "use": "sig",
      "alg": "RS256",
      "n": "2Zc5d0...",
      "e": "AQAB"
    }
  ]
}
```

---

## Client Secret Generation

The client secret is a JWT signed with your private key.

### JWT Structure

**Header:**
```json
{
  "alg": "ES256",
  "kid": "YOUR_KEY_ID"
}
```

**Payload:**
```json
{
  "iss": "YOUR_TEAM_ID",
  "iat": 1623345678,
  "exp": 1638897678,
  "aud": "https://appleid.apple.com",
  "sub": "YOUR_CLIENT_ID"
}
```

### Node.js Implementation

```javascript
const jwt = require('jsonwebtoken');
const fs = require('fs');

function generateClientSecret(config) {
  const { teamId, clientId, keyId, privateKeyPath } = config;
  const privateKey = fs.readFileSync(privateKeyPath);

  const now = Math.floor(Date.now() / 1000);

  return jwt.sign({
    iss: teamId,
    iat: now,
    exp: now + (86400 * 180),  // 180 days (max 6 months)
    aud: 'https://appleid.apple.com',
    sub: clientId
  }, privateKey, {
    algorithm: 'ES256',
    header: {
      alg: 'ES256',
      kid: keyId
    }
  });
}
```

### Python Implementation

```python
import jwt
import time
from pathlib import Path

def generate_client_secret(team_id: str, client_id: str, key_id: str, private_key_path: str) -> str:
    private_key = Path(private_key_path).read_text()

    now = int(time.time())

    payload = {
        "iss": team_id,
        "iat": now,
        "exp": now + (86400 * 180),  # 180 days
        "aud": "https://appleid.apple.com",
        "sub": client_id
    }

    headers = {
        "kid": key_id
    }

    return jwt.encode(payload, private_key, algorithm="ES256", headers=headers)
```

---

## Identity Token Validation

### Token Claims

When decoded, the identity token contains:

```json
{
  "iss": "https://appleid.apple.com",
  "aud": "com.example.app",
  "exp": 1623349278,
  "iat": 1623345678,
  "sub": "001234.abcdef1234567890abcdef1234567890.1234",
  "at_hash": "abc123...",
  "email": "user@example.com",
  "email_verified": "true",
  "is_private_email": "false",
  "auth_time": 1623345678,
  "nonce_supported": true,
  "real_user_status": 2,
  "transfer_sub": "001234.xyz..."
}
```

### Claim Descriptions

| Claim | Description |
|-------|-------------|
| `iss` | Always `https://appleid.apple.com` |
| `aud` | Your app's client ID |
| `exp` | Expiration timestamp |
| `iat` | Issued at timestamp |
| `sub` | **Unique user identifier** - stable for your team |
| `email` | User's email (may be private relay) |
| `email_verified` | Whether email is verified |
| `is_private_email` | Whether using Apple's private relay |
| `real_user_status` | Anti-fraud indicator (see below) |
| `transfer_sub` | For app transfer scenarios |

### Real User Status

| Value | Description |
|-------|-------------|
| 0 | Unsupported (older devices) |
| 1 | Unknown |
| 2 | Likely real user |

### Validation Steps

```javascript
const jwksClient = require('jwks-rsa');
const jwt = require('jsonwebtoken');

const client = jwksClient({
  jwksUri: 'https://appleid.apple.com/auth/keys',
  cache: true,
  cacheMaxAge: 86400000  // 24 hours
});

async function validateIdentityToken(idToken, expectedAudience, expectedNonce) {
  // 1. Decode without verification to get key ID
  const decoded = jwt.decode(idToken, { complete: true });

  if (!decoded) {
    throw new Error('Invalid token format');
  }

  // 2. Get public key from Apple's JWKS
  const key = await client.getSigningKey(decoded.header.kid);
  const publicKey = key.getPublicKey();

  // 3. Verify token
  const claims = jwt.verify(idToken, publicKey, {
    algorithms: ['RS256'],
    issuer: 'https://appleid.apple.com',
    audience: expectedAudience
  });

  // 4. Verify nonce if provided (prevents replay attacks)
  if (expectedNonce && claims.nonce !== expectedNonce) {
    throw new Error('Invalid nonce');
  }

  // 5. Additional checks
  if (claims.exp < Math.floor(Date.now() / 1000)) {
    throw new Error('Token expired');
  }

  return claims;
}
```

---

## Complete Authentication Flow

### Mobile App Flow

```
┌─────────┐                    ┌─────────┐                    ┌─────────┐
│  App    │                    │ Server  │                    │  Apple  │
└────┬────┘                    └────┬────┘                    └────┬────┘
     │                              │                              │
     │ 1. User taps "Sign in       │                              │
     │    with Apple"              │                              │
     │ ◄──────────────────────────►│                              │
     │                              │                              │
     │ 2. Apple auth sheet         │                              │
     │ ◄──────────────────────────────────────────────────────────►
     │                              │                              │
     │ 3. Receive authorization    │                              │
     │    code + identity token    │                              │
     │ ◄───────────────────────────│                              │
     │                              │                              │
     │ 4. Send to server           │                              │
     │ ────────────────────────────►                              │
     │                              │                              │
     │                              │ 5. Validate identity token  │
     │                              │ ────────────────────────────►
     │                              │ ◄────────────────────────────
     │                              │                              │
     │                              │ 6. Exchange code (optional)  │
     │                              │ ────────────────────────────►
     │                              │ ◄────────────────────────────
     │                              │                              │
     │ 7. Return session token     │                              │
     │ ◄────────────────────────────                              │
     │                              │                              │
```

### Web Flow

```
┌─────────┐                    ┌─────────┐                    ┌─────────┐
│ Browser │                    │ Server  │                    │  Apple  │
└────┬────┘                    └────┬────┘                    └────┬────┘
     │                              │                              │
     │ 1. Click "Sign in with     │                              │
     │    Apple" button            │                              │
     │ ────────────────────────────►                              │
     │                              │                              │
     │ 2. Redirect to Apple        │                              │
     │ ◄─────────────────────────────────────────────────────────►
     │                              │                              │
     │ 3. User authenticates       │                              │
     │ ◄──────────────────────────────────────────────────────────►
     │                              │                              │
     │ 4. Apple POSTs to           │                              │
     │    redirect_uri with code   │                              │
     │ ────────────────────────────►                              │
     │                              │                              │
     │                              │ 5. Exchange code for tokens │
     │                              │ ────────────────────────────►
     │                              │ ◄────────────────────────────
     │                              │                              │
     │ 6. Create session, redirect │                              │
     │ ◄────────────────────────────                              │
     │                              │                              │
```

---

## User Data on First Authorization

On first authorization only, Apple provides user info:

```json
{
  "name": {
    "firstName": "John",
    "lastName": "Doe"
  },
  "email": "john@example.com"
}
```

**Important:** Store this immediately - it's only sent once!

---

## Private Email Relay

When `is_private_email` is true:

- Email format: `xyz123@privaterelay.appleid.com`
- Messages forwarded to user's real email
- User can disable forwarding
- Configure relay in App Store Connect

---

## Account Deletion Requirement

**App Store Guideline 5.1.1(v):** Apps with account creation must support account deletion.

When deleting an account:

```javascript
async function deleteAppleAccount(refreshToken, clientSecret) {
  // 1. Revoke tokens with Apple
  await revokeToken(refreshToken, 'refresh_token', clientSecret);

  // 2. Delete user data from your database
  await database.users.delete(userId);

  // 3. Log for audit
  await auditLog.record('account_deleted', { userId, method: 'apple' });
}
```

---

## Error Codes

| Error | Description |
|-------|-------------|
| `invalid_request` | Missing or invalid parameter |
| `invalid_client` | Invalid client_id or client_secret |
| `invalid_grant` | Invalid or expired authorization code |
| `unauthorized_client` | Client not authorized |
| `unsupported_grant_type` | Grant type not supported |
| `invalid_scope` | Invalid scope value |

---

## Best Practices

1. **Store user by `sub` claim** - It's stable across sessions
2. **Cache client secret** - Regenerate before 6-month expiry
3. **Validate nonce** - Prevent replay attacks
4. **Handle private email** - Don't expose relay address to users
5. **Store name on first auth** - Only provided once
6. **Implement token revocation** - Required for account deletion
7. **Validate daily** - Refresh token validation once per day
8. **Handle real_user_status** - Consider for fraud detection
