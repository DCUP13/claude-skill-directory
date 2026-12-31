/**
 * App Store Server Notifications V2 Webhook Handler Template
 *
 * Complete implementation for handling Apple's subscription webhooks.
 */

import express, { Request, Response, NextFunction } from 'express';
import { SignedDataVerifier, Environment, NotificationTypeV2, Subtype } from '@apple/app-store-server-library';
import fs from 'fs';

// =============================================================================
// Configuration
// =============================================================================

interface WebhookConfig {
  appleRootCertPath: string;
  bundleId: string;
  appAppleId: number;
  environment: 'Production' | 'Sandbox';
}

const config: WebhookConfig = {
  appleRootCertPath: process.env.APPLE_ROOT_CERT_PATH || './AppleRootCA-G3.cer',
  bundleId: process.env.APP_BUNDLE_ID!,
  appAppleId: parseInt(process.env.APP_APPLE_ID!),
  environment: (process.env.APP_STORE_ENVIRONMENT as 'Production' | 'Sandbox') || 'Production'
};

// =============================================================================
// Verifier Setup
// =============================================================================

const appleRootCert = fs.readFileSync(config.appleRootCertPath);

const verifier = new SignedDataVerifier(
  [appleRootCert],
  true,  // enableOnlineChecks
  config.environment === 'Production' ? Environment.PRODUCTION : Environment.SANDBOX,
  config.bundleId,
  config.appAppleId
);

// =============================================================================
// Types
// =============================================================================

interface DecodedTransaction {
  transactionId: string;
  originalTransactionId: string;
  bundleId: string;
  productId: string;
  purchaseDate: number;
  expiresDate?: number;
  quantity: number;
  type: string;
  appAccountToken?: string;
  inAppOwnershipType: string;
  environment: string;
  price?: number;
  currency?: string;
}

interface DecodedRenewalInfo {
  originalTransactionId: string;
  autoRenewProductId: string;
  autoRenewStatus: number;
  expirationIntent?: number;
  gracePeriodExpiresDate?: number;
  isInBillingRetryPeriod?: boolean;
}

interface NotificationData {
  notificationType: string;
  subtype?: string;
  notificationUUID: string;
  transaction: DecodedTransaction;
  renewalInfo?: DecodedRenewalInfo;
}

// =============================================================================
// Express App
// =============================================================================

const app = express();
app.use(express.json({ limit: '1mb' }));

// =============================================================================
// Webhook Endpoint
// =============================================================================

app.post('/webhooks/apple', async (req: Request, res: Response) => {
  const startTime = Date.now();

  try {
    const { signedPayload } = req.body;

    if (!signedPayload) {
      console.error('[Webhook] Missing signedPayload');
      return res.status(400).json({ error: 'Missing signedPayload' });
    }

    // Verify and decode notification
    const notification = await verifier.verifyAndDecodeNotification(signedPayload);

    // Decode transaction info
    const transaction = await verifier.verifyAndDecodeTransaction(
      notification.data.signedTransactionInfo
    );

    // Decode renewal info if present
    let renewalInfo: DecodedRenewalInfo | undefined;
    if (notification.data.signedRenewalInfo) {
      renewalInfo = await verifier.verifyAndDecodeRenewalInfo(
        notification.data.signedRenewalInfo
      );
    }

    const notificationData: NotificationData = {
      notificationType: notification.notificationType,
      subtype: notification.subtype,
      notificationUUID: notification.notificationUUID,
      transaction: transaction as DecodedTransaction,
      renewalInfo: renewalInfo as DecodedRenewalInfo
    };

    console.log(`[Webhook] Received: ${notification.notificationType}${notification.subtype ? `/${notification.subtype}` : ''}`);

    // Process notification
    await processNotification(notificationData);

    const duration = Date.now() - startTime;
    console.log(`[Webhook] Processed in ${duration}ms`);

    // Always respond 200 to acknowledge receipt
    res.status(200).send();

  } catch (error) {
    console.error('[Webhook] Error:', error);

    // Still respond 200 to prevent Apple from retrying invalid payloads
    res.status(200).send();
  }
});

// =============================================================================
// Notification Processor
// =============================================================================

async function processNotification(data: NotificationData): Promise<void> {
  const { notificationType, subtype, transaction } = data;

  // Get user ID from app account token
  const userId = transaction.appAccountToken;

  if (!userId) {
    console.warn('[Webhook] No appAccountToken in transaction');
    // Handle anonymous transaction
  }

  switch (notificationType) {
    // New subscription
    case NotificationTypeV2.SUBSCRIBED:
      await handleSubscribed(data);
      break;

    // Renewal events
    case NotificationTypeV2.DID_RENEW:
      await handleRenewal(data);
      break;

    case NotificationTypeV2.DID_FAIL_TO_RENEW:
      await handleFailedRenewal(data);
      break;

    // Expiration
    case NotificationTypeV2.EXPIRED:
      await handleExpired(data);
      break;

    // Plan changes
    case NotificationTypeV2.DID_CHANGE_RENEWAL_PREF:
      await handlePlanChange(data);
      break;

    case NotificationTypeV2.DID_CHANGE_RENEWAL_STATUS:
      await handleRenewalStatusChange(data);
      break;

    // Grace period
    case NotificationTypeV2.GRACE_PERIOD_EXPIRED:
      await handleGracePeriodExpired(data);
      break;

    // Offers
    case NotificationTypeV2.OFFER_REDEEMED:
      await handleOfferRedeemed(data);
      break;

    // Refunds
    case NotificationTypeV2.REFUND:
      await handleRefund(data);
      break;

    case NotificationTypeV2.REFUND_DECLINED:
      await handleRefundDeclined(data);
      break;

    case NotificationTypeV2.REFUND_REVERSED:
      await handleRefundReversed(data);
      break;

    // Consumption request
    case NotificationTypeV2.CONSUMPTION_REQUEST:
      await handleConsumptionRequest(data);
      break;

    // Revocation
    case NotificationTypeV2.REVOKE:
      await handleRevoke(data);
      break;

    // Price increase
    case NotificationTypeV2.PRICE_INCREASE:
      await handlePriceIncrease(data);
      break;

    // Extension
    case NotificationTypeV2.RENEWAL_EXTENDED:
      await handleRenewalExtended(data);
      break;

    // Test notification
    case NotificationTypeV2.TEST:
      console.log('[Webhook] Test notification received');
      break;

    default:
      console.log(`[Webhook] Unhandled notification: ${notificationType}`);
  }
}

// =============================================================================
// Event Handlers
// =============================================================================

async function handleSubscribed(data: NotificationData): Promise<void> {
  const { subtype, transaction } = data;
  const userId = transaction.appAccountToken;

  if (subtype === Subtype.INITIAL_BUY) {
    console.log(`[Subscription] New subscription: ${userId} -> ${transaction.productId}`);

    // Create subscription record
    // await db.subscriptions.create({
    //   userId,
    //   productId: transaction.productId,
    //   originalTransactionId: transaction.originalTransactionId,
    //   status: 'active',
    //   expiresAt: new Date(transaction.expiresDate!),
    //   startedAt: new Date(transaction.purchaseDate)
    // });

    // Grant premium access
    // await grantPremiumAccess(userId);

    // Send welcome email
    // await sendEmail(userId, 'subscription_welcome');

  } else if (subtype === Subtype.RESUBSCRIBE) {
    console.log(`[Subscription] Resubscription: ${userId}`);

    // Reactivate subscription
    // await db.subscriptions.update(userId, {
    //   status: 'active',
    //   expiresAt: new Date(transaction.expiresDate!)
    // });

    // await grantPremiumAccess(userId);
  }
}

async function handleRenewal(data: NotificationData): Promise<void> {
  const { subtype, transaction } = data;
  const userId = transaction.appAccountToken;

  console.log(`[Renewal] Subscription renewed: ${userId}`);

  const wasBillingRecovery = subtype === Subtype.BILLING_RECOVERY;

  // Update expiration date
  // await db.subscriptions.update(userId, {
  //   status: 'active',
  //   expiresAt: new Date(transaction.expiresDate!),
  //   billingIssue: false
  // });

  if (wasBillingRecovery) {
    console.log(`[Renewal] Billing recovered for: ${userId}`);
    // await sendEmail(userId, 'billing_recovered');
  }
}

async function handleFailedRenewal(data: NotificationData): Promise<void> {
  const { subtype, transaction } = data;
  const userId = transaction.appAccountToken;

  const inGracePeriod = subtype === Subtype.GRACE_PERIOD;

  console.log(`[Renewal] Failed: ${userId}, grace period: ${inGracePeriod}`);

  // Update subscription status
  // await db.subscriptions.update(userId, {
  //   status: inGracePeriod ? 'grace_period' : 'billing_retry',
  //   billingIssue: true
  // });

  // Notify user
  // await sendEmail(userId, 'billing_issue');
  // await sendPushNotification(userId, 'Update your payment method');
}

async function handleExpired(data: NotificationData): Promise<void> {
  const { subtype, transaction } = data;
  const userId = transaction.appAccountToken;

  console.log(`[Expiration] Subscription expired: ${userId}, reason: ${subtype}`);

  // Map expiration reason
  const reasonMap: Record<string, string> = {
    [Subtype.VOLUNTARY]: 'customer_canceled',
    [Subtype.BILLING_RETRY]: 'billing_failed',
    [Subtype.PRICE_INCREASE]: 'price_increase_declined',
    [Subtype.PRODUCT_NOT_FOR_SALE]: 'product_unavailable'
  };

  const reason = reasonMap[subtype || ''] || 'unknown';

  // Update subscription
  // await db.subscriptions.update(userId, {
  //   status: 'expired',
  //   expirationReason: reason,
  //   expiredAt: new Date()
  // });

  // Revoke access
  // await revokePremiumAccess(userId);

  // Send win-back email
  // await sendEmail(userId, 'subscription_expired', { reason });
}

async function handlePlanChange(data: NotificationData): Promise<void> {
  const { subtype, transaction, renewalInfo } = data;
  const userId = transaction.appAccountToken;

  const isUpgrade = subtype === Subtype.UPGRADE;
  const isDowngrade = subtype === Subtype.DOWNGRADE;

  console.log(`[Plan] Change: ${userId}, ${subtype}, new product: ${renewalInfo?.autoRenewProductId}`);

  if (isUpgrade) {
    // Upgrade takes effect immediately
    // await db.subscriptions.update(userId, {
    //   productId: transaction.productId,
    //   expiresAt: new Date(transaction.expiresDate!)
    // });

    // Upgrade access level immediately
    // await upgradeAccess(userId, transaction.productId);
  } else if (isDowngrade) {
    // Downgrade takes effect at next renewal
    // await db.subscriptions.update(userId, {
    //   pendingProductId: renewalInfo?.autoRenewProductId
    // });
  }
}

async function handleRenewalStatusChange(data: NotificationData): Promise<void> {
  const { subtype, transaction } = data;
  const userId = transaction.appAccountToken;

  const autoRenewEnabled = subtype === Subtype.AUTO_RENEW_ENABLED;

  console.log(`[AutoRenew] Status changed: ${userId}, enabled: ${autoRenewEnabled}`);

  // Update auto-renew status
  // await db.subscriptions.update(userId, {
  //   autoRenewEnabled
  // });

  if (!autoRenewEnabled) {
    // Track for win-back campaigns
    // await analytics.track('auto_renew_disabled', { userId });
  }
}

async function handleGracePeriodExpired(data: NotificationData): Promise<void> {
  const { transaction } = data;
  const userId = transaction.appAccountToken;

  console.log(`[Grace] Period expired: ${userId}`);

  // Update subscription
  // await db.subscriptions.update(userId, {
  //   status: 'billing_retry',
  //   gracePeriodExpired: true
  // });

  // Consider limiting access
  // await limitAccess(userId);
}

async function handleOfferRedeemed(data: NotificationData): Promise<void> {
  const { subtype, transaction } = data;
  const userId = transaction.appAccountToken;

  console.log(`[Offer] Redeemed: ${userId}, subtype: ${subtype}`);

  // Track offer redemption
  // await analytics.track('offer_redeemed', {
  //   userId,
  //   productId: transaction.productId,
  //   subtype
  // });
}

async function handleRefund(data: NotificationData): Promise<void> {
  const { transaction } = data;
  const userId = transaction.appAccountToken;

  console.log(`[Refund] Processed: ${userId}, transaction: ${transaction.transactionId}`);

  // Revoke access
  // await db.subscriptions.update(userId, {
  //   status: 'refunded'
  // });

  // await revokePremiumAccess(userId);

  // Audit log
  // await auditLog.record('refund', {
  //   userId,
  //   transactionId: transaction.transactionId,
  //   productId: transaction.productId,
  //   amount: transaction.price
  // });
}

async function handleRefundDeclined(data: NotificationData): Promise<void> {
  const { transaction } = data;

  console.log(`[Refund] Declined for transaction: ${transaction.transactionId}`);

  // Log for records
  // await auditLog.record('refund_declined', { transaction });
}

async function handleRefundReversed(data: NotificationData): Promise<void> {
  const { transaction } = data;
  const userId = transaction.appAccountToken;

  console.log(`[Refund] Reversed: ${userId}`);

  // Restore access
  // await db.subscriptions.update(userId, {
  //   status: 'active'
  // });

  // await grantPremiumAccess(userId);
}

async function handleConsumptionRequest(data: NotificationData): Promise<void> {
  const { transaction } = data;
  const userId = transaction.appAccountToken;

  console.log(`[Consumption] Request for: ${userId}`);

  // IMPORTANT: Must respond within 12 hours
  // Gather user data and send consumption info

  // const user = await db.users.findById(userId);
  // const consumptionData = calculateConsumptionData(user);
  // await sendConsumptionInfo(transaction.transactionId, consumptionData);
}

async function handleRevoke(data: NotificationData): Promise<void> {
  const { transaction } = data;
  const userId = transaction.appAccountToken;

  console.log(`[Revoke] Access revoked: ${userId}`);

  // Family sharing was removed or other revocation
  // await db.subscriptions.update(userId, {
  //   status: 'revoked'
  // });

  // await revokePremiumAccess(userId);
}

async function handlePriceIncrease(data: NotificationData): Promise<void> {
  const { subtype, transaction } = data;
  const userId = transaction.appAccountToken;

  if (subtype === Subtype.PENDING) {
    console.log(`[Price] Increase pending consent: ${userId}`);
    // User needs to consent to price increase
    // await sendEmail(userId, 'price_increase_pending');

  } else if (subtype === Subtype.ACCEPTED) {
    console.log(`[Price] Increase accepted: ${userId}`);
    // Update subscription with new price
    // await db.subscriptions.update(userId, {
    //   priceIncreaseAccepted: true
    // });
  }
}

async function handleRenewalExtended(data: NotificationData): Promise<void> {
  const { transaction } = data;
  const userId = transaction.appAccountToken;

  console.log(`[Extension] Renewal extended: ${userId}`);

  // Update expiration date
  // await db.subscriptions.update(userId, {
  //   expiresAt: new Date(transaction.expiresDate!)
  // });
}

// =============================================================================
// Health Check
// =============================================================================

app.get('/health', (req: Request, res: Response) => {
  res.json({
    status: 'ok',
    environment: config.environment,
    bundleId: config.bundleId
  });
});

// =============================================================================
// Start Server
// =============================================================================

const PORT = process.env.PORT || 3000;

app.listen(PORT, () => {
  console.log(`Apple Webhook Server running on port ${PORT}`);
  console.log(`Environment: ${config.environment}`);
  console.log(`Bundle ID: ${config.bundleId}`);
});

export { app, processNotification };
