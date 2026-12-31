/**
 * Apple API JWT Generator Template
 *
 * Use this template for generating JWTs for Apple APIs:
 * - App Store Connect API
 * - App Store Server API
 * - Sign in with Apple
 */

import jwt from 'jsonwebtoken';
import fs from 'fs';
import path from 'path';

// =============================================================================
// Configuration
// =============================================================================

interface AppleAPIConfig {
  issuerId: string;
  keyId: string;
  privateKeyPath: string;
  bundleId?: string;  // Required for App Store Server API
}

interface SignInWithAppleConfig {
  teamId: string;
  clientId: string;
  keyId: string;
  privateKeyPath: string;
}

// =============================================================================
// App Store Connect API JWT
// =============================================================================

/**
 * Generate JWT for App Store Connect API
 *
 * @param config - API configuration
 * @returns Signed JWT token (valid for 20 minutes)
 *
 * @example
 * const token = generateAppStoreConnectJWT({
 *   issuerId: 'xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx',
 *   keyId: 'XXXXXXXXXX',
 *   privateKeyPath: './AuthKey_XXXXXXXXXX.p8'
 * });
 */
export function generateAppStoreConnectJWT(config: AppleAPIConfig): string {
  const { issuerId, keyId, privateKeyPath } = config;

  const privateKey = fs.readFileSync(path.resolve(privateKeyPath), 'utf8');

  const now = Math.floor(Date.now() / 1000);

  const payload = {
    iss: issuerId,
    iat: now,
    exp: now + 1200,  // 20 minutes (maximum allowed)
    aud: 'appstoreconnect-v1'
  };

  return jwt.sign(payload, privateKey, {
    algorithm: 'ES256',
    header: {
      alg: 'ES256',
      kid: keyId,
      typ: 'JWT'
    }
  });
}

// =============================================================================
// App Store Server API JWT
// =============================================================================

/**
 * Generate JWT for App Store Server API
 *
 * @param config - API configuration (bundleId required)
 * @returns Signed JWT token (valid for 20 minutes)
 *
 * @example
 * const token = generateAppStoreServerJWT({
 *   issuerId: 'xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx',
 *   keyId: 'XXXXXXXXXX',
 *   privateKeyPath: './AuthKey_XXXXXXXXXX.p8',
 *   bundleId: 'com.example.app'
 * });
 */
export function generateAppStoreServerJWT(config: AppleAPIConfig): string {
  const { issuerId, keyId, privateKeyPath, bundleId } = config;

  if (!bundleId) {
    throw new Error('bundleId is required for App Store Server API');
  }

  const privateKey = fs.readFileSync(path.resolve(privateKeyPath), 'utf8');

  const now = Math.floor(Date.now() / 1000);

  const payload = {
    iss: issuerId,
    iat: now,
    exp: now + 1200,  // 20 minutes
    aud: 'appstoreconnect-v1',
    bid: bundleId
  };

  return jwt.sign(payload, privateKey, {
    algorithm: 'ES256',
    header: {
      alg: 'ES256',
      kid: keyId,
      typ: 'JWT'
    }
  });
}

// =============================================================================
// Sign in with Apple Client Secret
// =============================================================================

/**
 * Generate client secret for Sign in with Apple
 *
 * @param config - Sign in with Apple configuration
 * @param expiresInDays - Expiration in days (max 180)
 * @returns Signed client secret JWT
 *
 * @example
 * const clientSecret = generateSignInWithAppleClientSecret({
 *   teamId: 'XXXXXXXXXX',
 *   clientId: 'com.example.app',
 *   keyId: 'XXXXXXXXXX',
 *   privateKeyPath: './AuthKey_XXXXXXXXXX.p8'
 * });
 */
export function generateSignInWithAppleClientSecret(
  config: SignInWithAppleConfig,
  expiresInDays: number = 180
): string {
  const { teamId, clientId, keyId, privateKeyPath } = config;

  if (expiresInDays > 180) {
    throw new Error('Client secret cannot expire more than 180 days in the future');
  }

  const privateKey = fs.readFileSync(path.resolve(privateKeyPath), 'utf8');

  const now = Math.floor(Date.now() / 1000);

  const payload = {
    iss: teamId,
    iat: now,
    exp: now + (86400 * expiresInDays),
    aud: 'https://appleid.apple.com',
    sub: clientId
  };

  return jwt.sign(payload, privateKey, {
    algorithm: 'ES256',
    header: {
      alg: 'ES256',
      kid: keyId
    }
  });
}

// =============================================================================
// Promotional Offer Signature
// =============================================================================

interface PromotionalOfferParams {
  bundleId: string;
  keyId: string;
  productId: string;
  offerId: string;
  appAccountToken: string;
  privateKeyPath: string;
}

/**
 * Generate signature for promotional offers
 *
 * @param params - Promotional offer parameters
 * @returns Object with signature and parameters
 *
 * @example
 * const offer = generatePromotionalOfferSignature({
 *   bundleId: 'com.example.app',
 *   keyId: 'XXXXXXXXXX',
 *   productId: 'com.example.subscription.monthly',
 *   offerId: 'OFFER_CODE',
 *   appAccountToken: 'user-uuid',
 *   privateKeyPath: './SubscriptionKey.p8'
 * });
 */
export function generatePromotionalOfferSignature(params: PromotionalOfferParams): {
  signature: string;
  nonce: string;
  timestamp: number;
  keyId: string;
} {
  const crypto = require('crypto');

  const { bundleId, keyId, productId, offerId, appAccountToken, privateKeyPath } = params;

  const nonce = crypto.randomUUID();
  const timestamp = Date.now();

  // Create payload with invisible separator (U+2063)
  const separator = '\u2063';
  const payload = [
    bundleId,
    keyId,
    productId,
    offerId,
    appAccountToken,
    nonce,
    timestamp.toString()
  ].join(separator);

  const privateKey = fs.readFileSync(path.resolve(privateKeyPath), 'utf8');

  const sign = crypto.createSign('SHA256');
  sign.update(payload);
  const signature = sign.sign(privateKey, 'base64');

  return {
    signature,
    nonce,
    timestamp,
    keyId
  };
}

// =============================================================================
// JWT Manager with Caching
// =============================================================================

/**
 * JWT Manager with automatic refresh
 *
 * Caches tokens and refreshes before expiration.
 */
export class AppleJWTManager {
  private config: AppleAPIConfig;
  private token: string | null = null;
  private tokenExpiry: number = 0;

  constructor(config: AppleAPIConfig) {
    this.config = config;
  }

  /**
   * Get valid JWT for App Store Connect API
   * Automatically refreshes if expired or expiring soon
   */
  getAppStoreConnectToken(): string {
    const now = Math.floor(Date.now() / 1000);

    // Refresh if expired or expiring in less than 60 seconds
    if (!this.token || this.tokenExpiry - now < 60) {
      this.token = generateAppStoreConnectJWT(this.config);
      this.tokenExpiry = now + 1200;
    }

    return this.token;
  }

  /**
   * Get valid JWT for App Store Server API
   */
  getAppStoreServerToken(): string {
    const now = Math.floor(Date.now() / 1000);

    if (!this.token || this.tokenExpiry - now < 60) {
      this.token = generateAppStoreServerJWT(this.config);
      this.tokenExpiry = now + 1200;
    }

    return this.token;
  }

  /**
   * Force token refresh
   */
  refresh(): void {
    this.token = null;
    this.tokenExpiry = 0;
  }
}

// =============================================================================
// Usage Examples
// =============================================================================

/*
// App Store Connect API
const connectJWT = generateAppStoreConnectJWT({
  issuerId: process.env.APP_STORE_ISSUER_ID!,
  keyId: process.env.APP_STORE_KEY_ID!,
  privateKeyPath: process.env.APP_STORE_PRIVATE_KEY_PATH!
});

// App Store Server API
const serverJWT = generateAppStoreServerJWT({
  issuerId: process.env.APP_STORE_ISSUER_ID!,
  keyId: process.env.APP_STORE_KEY_ID!,
  privateKeyPath: process.env.APP_STORE_PRIVATE_KEY_PATH!,
  bundleId: process.env.APP_BUNDLE_ID!
});

// Sign in with Apple
const clientSecret = generateSignInWithAppleClientSecret({
  teamId: process.env.APPLE_TEAM_ID!,
  clientId: process.env.APPLE_CLIENT_ID!,
  keyId: process.env.APPLE_KEY_ID!,
  privateKeyPath: process.env.APPLE_PRIVATE_KEY_PATH!
});

// Using JWT Manager
const jwtManager = new AppleJWTManager({
  issuerId: process.env.APP_STORE_ISSUER_ID!,
  keyId: process.env.APP_STORE_KEY_ID!,
  privateKeyPath: process.env.APP_STORE_PRIVATE_KEY_PATH!,
  bundleId: process.env.APP_BUNDLE_ID!
});

const token = jwtManager.getAppStoreServerToken();
*/
