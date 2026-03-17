# Razorpay Payment Gateway Integration

This document explains the Razorpay payment gateway integration in the e-commerce backend.

## Features

- **Test Mode Support**: Automatically uses test credentials when production keys are not configured
- **Custom Checkout Page**: Dedicated payment page with Razorpay modal integration
- **Webhook Support**: Automatic payment status updates via webhooks
- **Payment Verification**: Secure signature verification for all payments
- **Refund Support**: Initiate refunds directly through the API

## Setup

### 1. Get Razorpay Credentials

1. Sign up at [Razorpay Dashboard](https://dashboard.razorpay.com/)
2. Go to Settings → API Keys
3. Generate Test Keys (for development) or Live Keys (for production)

### 2. Configure Backend

Update `.env` file with your Razorpay credentials:

```env
# Test Mode (Development)
RAZORPAY_KEY_ID=rzp_test_1234567890
RAZORPAY_KEY_SECRET=test_secret_1234567890

# Production Mode
# RAZORPAY_KEY_ID=rzp_live_xxxxxxxxxxxx
# RAZORPAY_KEY_SECRET=xxxxxxxxxxxxxxxxxxxx
```

### 3. Install Razorpay SDK

```bash
pip install razorpay
```

## API Endpoints

### 1. Initiate Payment

```http
POST /api/v1/payments/initiate
Content-Type: application/json
Authorization: Bearer <token>

{
  "order_id": 123,
  "gateway": "razorpay"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "payment_id": 1,
    "gateway_order_id": "order_xxxxxxxxxxxx",
    "amount": 999.00,
    "currency": "INR",
    "key_id": "rzp_test_1234567890",
    "order_number": "ORD-123456",
    "customer_name": "John Doe",
    "customer_email": "john@example.com",
    "customer_phone": "+91 9876543210",
    "is_test_mode": true
  }
}
```

### 2. Verify Payment

```http
POST /api/v1/payments/verify
Content-Type: application/json
Authorization: Bearer <token>

{
  "order_id": 123,
  "gateway": "razorpay",
  "gateway_payment_id": "pay_xxxxxxxxxxxx",
  "gateway_order_id": "order_xxxxxxxxxxxx",
  "signature": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "message": "Payment verified successfully",
    "status": "success"
  }
}
```

### 3. Get Payment Status

```http
GET /api/v1/payments/status/{order_id}
Authorization: Bearer <token>
```

**Response:**
```json
{
  "success": true,
  "data": {
    "order_id": 123,
    "order_number": "ORD-123456",
    "payment_id": 1,
    "gateway_payment_id": "pay_xxxxxxxxxxxx",
    "gateway_order_id": "order_xxxxxxxxxxxx",
    "amount": 999.00,
    "currency": "INR",
    "status": "success",
    "gateway": "razorpay",
    "paid_at": "2024-01-15T10:30:00Z",
    "created_at": "2024-01-15T10:25:00Z"
  }
}
```

### 4. Webhook Handler

```http
POST /api/v1/payments/webhook/razorpay
Content-Type: application/json
X-Razorpay-Signature: <signature>
```

**Supported Events:**
- `payment.captured` - Marks payment as successful
- `payment.failed` - Marks payment as failed
- `payment.refunded` - Marks payment as refunded

## Frontend Integration

### Payment Checkout Flow

1. User completes checkout form and selects "Razorpay" payment
2. Order is created with `payment_status = "pending"`
3. User is redirected to `/payment/{order_id}`
4. PaymentCheckout component:
   - Initiates payment via API
   - Opens Razorpay modal automatically
   - Handles payment success/failure
   - Verifies payment signature
   - Redirects to order success page

### Test Payment Cards

Use these test cards in test mode:

| Card Number | Type | CVV | Result |
|-------------|------|-----|--------|
| 4111 1111 1111 1111 | Visa | 123 | Success |
| 5555 5555 5555 4444 | Mastercard | 123 | Success |
| 4000 0000 0000 0010 | Visa | 123 | Failure |

### Test UPI

Use: `success@razorpay` for successful UPI payments

## Webhook Setup

### 1. Configure in Razorpay Dashboard

1. Go to Settings → Webhooks
2. Add Endpoint: `https://your-domain.com/api/v1/payments/webhook/razorpay`
3. Select Events:
   - Payment Captured
   - Payment Failed
   - Payment Refunded
4. Save and copy the webhook secret

### 2. Add Webhook Secret to .env

```env
RAZORPAY_WEBHOOK_SECRET=your_webhook_secret_here
```

## Security Features

1. **Signature Verification**: All payments are verified using Razorpay's signature
2. **Webhook Signature**: Webhooks are verified using HMAC-SHA256
3. **Test Mode Detection**: Automatically detects and handles test mode
4. **Order Notes**: Order ID stored in Razorpay order notes for webhook correlation

## Error Handling

The integration handles:
- Network failures
- Payment gateway errors
- Signature verification failures
- Webhook processing errors
- Refund failures

## Testing

### Local Testing

1. Start backend: `python -m uvicorn main:app --reload`
2. Start frontend: `npm run dev`
3. Create an order and select Razorpay payment
4. Use test card: `4111 1111 1111 1111`, CVV: `123`
5. Verify payment success and order update

### Webhook Testing

Use Razorpay's webhook testing feature:
1. Go to Settings → Webhooks in Razorpay dashboard
2. Select your webhook
3. Click "Test Webhook"
4. Select event type and send test payload

## Production Deployment

1. Replace test keys with live keys in `.env`
2. Set up HTTPS for webhook endpoint
3. Configure webhook URL in Razorpay dashboard
4. Test with small real payments before going live
5. Monitor webhook logs for any failures

## Troubleshooting

### Payment Not Updating

1. Check webhook logs in Razorpay dashboard
2. Verify webhook signature is correct
3. Check backend logs for webhook processing errors
4. Ensure order ID is passed in Razorpay order notes

### Signature Verification Failed

1. Verify you're using the correct key secret
2. Check that the signature is passed correctly
3. Ensure request body is not modified before verification

### Test Mode Issues

1. Clear browser cache
2. Verify `is_test_mode` flag in payment response
3. Use test card numbers, not real cards
