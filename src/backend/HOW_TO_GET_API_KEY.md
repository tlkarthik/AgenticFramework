# 🔑 **How to Get X-API-Key for Widget**

## **Quick Answer**

**X-API-Key** is used by your **website widget** to search products.

**Steps:**
1. Login to dashboard → Get JWT token
2. Go to Settings → Create API key
3. Copy the key (shown **only once**)
4. Use in widget: `X-API-Key: nxr_live_abc123...`

---

## **Detailed Flow**

### **Step 1: Signup or Login**

**Signup (First Time):**
```bash
curl -X POST http://localhost:8000/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "retailer@store.com",
    "password": "SecurePass123!",
    "store_name": "My Retail Store"
  }' | jq -r '.access_token' > token.txt
```

**OR Login (Existing User):**
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "retailer@store.com",
    "password": "SecurePass123!"
  }' | jq -r '.access_token' > token.txt
```

✅ **You now have:** JWT token saved in `token.txt`

---

### **Step 2: Create API Key**

```bash
curl -X POST http://localhost:8000/api/settings/api-keys \
  -H "Authorization: Bearer $(cat token.txt)" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Production Widget",
    "scopes": ["search", "click"]
  }' | tee apikey-response.json
```

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "key": "nxr_live_1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p",
  "key_prefix": "nxr_live_1a2b3c4d",
  "name": "Production Widget",
  "scopes": ["search", "click"],
  "created_at": "2026-06-13T10:30:00Z",
  "expires_at": null
}
```

⚠️ **CRITICAL:** The full `key` is shown **ONLY ONCE**. Save it now!

✅ **You now have:** API key `nxr_live_1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p`

---

### **Step 3: Use API Key in Widget**

**Widget Search:**
```bash
curl -X POST http://localhost:8000/v1/search \
  -H "X-API-Key: nxr_live_1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p" \
  -H "X-Consent-Token: user_consent_12345" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "laptop",
    "top_k": 10,
    "session_id": "session_abc123"
  }'
```

**Response:**
```json
{
  "results": [
    {
      "sku": "LAP001",
      "title": "Dell XPS 15 Laptop",
      "price": 89999,
      "score": 0.92
    }
  ],
  "total_found": 25,
  "latency_ms": 143
}
```

✅ **Widget works!** Your search API is now accessible.

---

## **In Browser (Swagger UI)**

### **Method 1: Use Swagger UI**

1. Open http://localhost:8000/api-docs
2. Click **"Authorize"** (🔓 button, top-right)
3. **BearerAuth section:**
   - Paste your JWT token
   - Click "Authorize"
4. **Close** authorization modal
5. Navigate to **"⚙️ Settings"** section
6. Find **POST /api/settings/api-keys**
7. Click **"Try it out"**
8. Edit request body:
   ```json
   {
     "name": "My Widget Key",
     "scopes": ["search", "click"]
   }
   ```
9. Click **"Execute"**
10. **Copy the `key` from response** (full value starting with `nxr_live_...`)

✅ **You now have your API key!**

---

### **Method 2: Using Widget Search in Swagger**

1. Still in Swagger UI
2. Click **"Authorize"** again
3. **ApiKeyAuth section:**
   - Paste your API key (from step above)
   - Click "Authorize"
4. Navigate to **"🔍 Widget Search"** section
5. Try **POST /v1/search**
6. Click **"Try it out"**
7. Edit request:
   ```json
   {
     "query": "laptop",
     "top_k": 5
   }
   ```
8. Click **"Execute"**

✅ **Search works with your API key!**

---

## **API Key Types**

Nexora supports **2 types of API keys:**

### **1. Production Keys** (Start with `nxr_live_`)
- For **production website**
- Never expires (unless you revoke it)
- Full rate limits (100 req/min)
- Example: `nxr_live_a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6`

### **2. Test Keys** (Start with `nxr_test_`)
- For **development/testing**
- Can have shorter expiry
- Lower rate limits
- Example: `nxr_test_x1y2z3a4b5c6d7e8f9g0h1i2j3k4l5m6`

**Currently all keys are production keys.**

---

## **Managing API Keys**

### **List All Keys**
```bash
curl http://localhost:8000/api/settings/api-keys \
  -H "Authorization: Bearer $(cat token.txt)"
```

**Response:**
```json
{
  "keys": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "key_prefix": "nxr_live_1a2b3c4d",
      "name": "Production Widget",
      "scopes": ["search", "click"],
      "created_at": "2026-06-13T10:30:00Z",
      "last_used_at": "2026-06-13T12:45:00Z"
    }
  ]
}
```

⚠️ **Note:** Full key is **never shown again** after creation.

---

### **Revoke API Key**
```bash
curl -X DELETE http://localhost:8000/api/settings/api-keys/550e8400-e29b-41d4-a716-446655440000 \
  -H "Authorization: Bearer $(cat token.txt)"
```

**Response:**
```json
{
  "message": "API key revoked successfully"
}
```

✅ Key is now invalid. Widget will stop working.

---

## **Security Best Practices**

### **✅ DO:**
- Create separate keys for dev/staging/production
- Store keys in environment variables (never in code)
- Rotate keys periodically (every 90 days)
- Revoke immediately if leaked
- Use descriptive names ("Production Widget v2", "Mobile App")

### **❌ DON'T:**
- Commit keys to Git
- Share keys in Slack/email (share dashboard login instead)
- Use same key across environments
- Hardcode in JavaScript (use server-side proxy)

---

## **Widget Embed Code**

Once you have your API key, embed the widget:

```html
<!-- Nexora Search Widget -->
<script async src="https://cdn.nexora.ai/widget.js"></script>
<div
  id="nexora-widget"
  data-api-key="nxr_live_your_key_here"
  data-language="en"
></div>
```

The widget will use this API key for all search requests.

---

## **Troubleshooting**

### **Error: "Invalid API key"**
- ❌ Key was revoked
- ❌ Key typo (check full string)
- ❌ Using test key in production

**Fix:** Create new key in Settings

---

### **Error: "API key required"**
- ❌ Missing `X-API-Key` header
- ❌ Header name typo (must be exact)

**Fix:**
```bash
# Correct
-H "X-API-Key: nxr_live_..."

# Wrong (will fail)
-H "Api-Key: nxr_live_..."
-H "Authorization: nxr_live_..."
```

---

### **Error: "Rate limit exceeded"**
- ❌ More than 100 requests per minute
- ❌ Multiple widgets using same key

**Fix:**
- Create separate keys per widget/domain
- Implement caching in your frontend
- Debounce search queries (wait 300ms)

---

## **Complete Example (Copy-Paste)**

```bash
#!/bin/bash
# Complete flow to get and use API key

# 1. Login
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@nexora.ai","password":"SecurePass123!"}' \
  | jq -r '.access_token')

echo "Got JWT token: ${TOKEN:0:20}..."

# 2. Create API key
API_KEY=$(curl -s -X POST http://localhost:8000/api/settings/api-keys \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Test Widget","scopes":["search","click"]}' \
  | jq -r '.key')

echo "Got API key: ${API_KEY:0:20}..."

# 3. Test widget search
curl -X POST http://localhost:8000/v1/search \
  -H "X-API-Key: $API_KEY" \
  -H "X-Consent-Token: test_consent" \
  -H "Content-Type: application/json" \
  -d '{"query":"laptop","top_k":5}'

echo ""
echo "✅ API key is working!"
```

Save as `get-api-key.sh` and run: `bash get-api-key.sh`

---

## **Quick Reference**

| Action | Endpoint | Auth | Method |
|--------|----------|------|--------|
| Create key | `/api/settings/api-keys` | JWT | POST |
| List keys | `/api/settings/api-keys` | JWT | GET |
| Revoke key | `/api/settings/api-keys/{id}` | JWT | DELETE |
| Use key | `/v1/search` | API Key | POST |

**Key Header:** `X-API-Key: nxr_live_...`

---

## **Summary**

1. **Login** → Get JWT token
2. **POST /api/settings/api-keys** → Get API key (shown once!)
3. **Save it securely**
4. **Use in widget:** `X-API-Key: nxr_live_...`

**Need help?** Check Swagger UI at http://localhost:8000/api-docs

