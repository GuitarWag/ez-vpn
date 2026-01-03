# QR Code iOS Fix

## Issue
The WireGuard configuration worked on macOS but the QR code showed as invalid on iOS WireGuard app.

## Root Cause
The frontend was displaying the **backend-generated QR code** which contained the placeholder `<CLIENT_PRIVATE_KEY>` instead of the actual client private key.

**Why it worked on macOS:**
- The downloaded config file had the placeholder replaced by the frontend
- Users manually imported the corrected text file

**Why QR code failed on iOS:**
- The backend QR code embedded the placeholder `<CLIENT_PRIVATE_KEY>`
- iOS WireGuard app rejected the invalid private key

## The Fix

### Frontend Change (`frontend/src/components/vpn/VpnConfiguration.tsx:82-83`)

**Before:**
```tsx
{vpnData.qr_code ? (
  <img src={`data:image/png;base64,${vpnData.qr_code}`} ... />
) : (
  <QRCodeSVG value={finalConfig} size={256} level="M" />
)}
```

**After:**
```tsx
{/* Always use frontend-generated QR code with real private key */}
<QRCodeSVG value={finalConfig} size={256} level="M" />
```

### What Changed
- Removed the backend QR code fallback
- Frontend now **always** generates the QR code using `finalConfig`
- `finalConfig` has the placeholder replaced with the real private key (line 21)

## Security Note
This approach is **correct and secure**:
- ✅ Client generates keypair in the browser
- ✅ Only the **public key** is sent to the server
- ✅ Private key stays in the frontend and is embedded in the QR code
- ✅ Backend never sees or stores the client's private key

## Testing

### Before Deployment:
```bash
# Start frontend
cd frontend
npm run dev
```

### After Provisioning:
1. Scan the QR code with iOS WireGuard app
2. Should import successfully without errors
3. Config will have the real private key embedded

### Validation:
Use the config validator to check the generated config:
```bash
cd backend
cat config.conf | python3 validate_wireguard_config.py -
```

Expected output:
```
✅ Configuration is VALID
```

## Files Modified
- `frontend/src/components/vpn/VpnConfiguration.tsx` - Always use frontend QR generator

## Next Steps
**Optional:** Remove QR code generation from backend entirely since it's no longer used:
- `backend/app/api/v1/provision.py:233` - Remove QR generation
- `backend/app/utils/wireguard.py:342-394` - Can keep for future use

---

**Generated:** 2025-12-30
**Issue:** QR code invalid on iOS
**Status:** ✅ Fixed
