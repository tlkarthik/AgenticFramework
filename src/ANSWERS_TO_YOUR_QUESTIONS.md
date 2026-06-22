# ✅ **Answers to Your Questions**

---

## **Question 1: Why "server: uvicorn" in response headers?**

### **Answer:**
This is a **security risk** - exposing your tech stack helps attackers find vulnerabilities.

### **✅ Fixed:**

**Added two protections:**

1. **Uvicorn Config:**
```python
uvicorn.run(
    "main:app",
    server_header=False,  # ✅ Suppress header
)
```

2. **Middleware:**
```python
@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    response = await call_next(request)
    response.headers["Server"] = ""  # ✅ Remove server header
    return response
```

### **Test It:**
```bash
curl -I http://localhost:8000/health

# Before:
server: uvicorn  ❌

# After:
server:          ✅ (empty)
```

---

## **Question 2: What is `http://localhost:8000/openapi.json`?**

### **Answer:**
It's the **machine-readable API specification** in OpenAPI 3.0 format.

### **Think of it as:**
```
┌─────────────────────────────────────────────┐
│  /openapi.json                              │
│  (Raw JSON - machine readable)              │
│  "Source code" of your API                  │
└──────────────────┬──────────────────────────┘
                   │
                   ├──────────────┐
                   ▼              ▼
        ┌──────────────────┐  ┌──────────────────┐
        │  /api-docs       │  │  /api-reference  │
        │  Swagger UI      │  │  ReDoc           │
        │  (Interactive)   │  │  (Documentation) │
        └──────────────────┘  └──────────────────┘
```

### **What Each Does:**

| URL | Purpose | Who Uses It | Best For |
|-----|---------|-------------|----------|
| `/openapi.json` | Raw API spec (JSON) | Tools, CI/CD | Generate SDKs, Postman import |
| `/api-docs` | Swagger UI | Developers | **Testing APIs interactively** |
| `/api-reference` | ReDoc | Everyone | Reading documentation |

### **Use Cases:**

**1. Interactive Testing (Swagger UI):**
```
Visit: http://localhost:8000/api-docs

✅ Test endpoints in browser
✅ "Authorize" button for JWT
✅ See request/response live
```

**2. Documentation (ReDoc):**
```
Visit: http://localhost:8000/api-reference

✅ Clean, readable docs
✅ Search functionality
✅ Share with frontend team
```

**3. Generate TypeScript SDK:**
```bash
npx openapi-typescript \
  http://localhost:8000/openapi.json \
  -o types/api.ts
```

**4. Import to Postman:**
```
Postman → Import → Link
http://localhost:8000/openapi.json
→ All 34 endpoints imported!
```

### **Should it be public?**

**✅ Yes (Recommended):**
- Needed for Swagger UI to work
- Standard practice (Stripe, Twilio, GitHub all expose it)
- No security risk (just API structure, no secrets)

**⚠️ Optional:** Protect with auth if API is internal-only

**Current Setup:** Public (accessible without auth)

---

## **Question 3: How do I get X-API-Key?**

### **Answer:**
X-API-Key is for **widget integration** on your website.

### **Quick Steps:**

```bash
# 1. Login to get JWT
curl -X POST http://localhost:8000/api/auth/login \
  -d '{"email":"your@email.com","password":"password"}' \
  | jq -r '.access_token' > token.txt

# 2. Create API key
curl -X POST http://localhost:8000/api/settings/api-keys \
  -H "Authorization: Bearer $(cat token.txt)" \
  -d '{"name":"My Widget","scopes":["search"]}' \
  | jq -r '.key' > apikey.txt

# 3. Use API key
curl -X POST http://localhost:8000/v1/search \
  -H "X-API-Key: $(cat apikey.txt)" \
  -d '{"query":"laptop"}'
```

### **In Browser (Swagger UI):**

1. Open **http://localhost:8000/api-docs**
2. Click **"Authorize"** (🔓 top-right)
3. **BearerAuth:**
   - Signup or login first
   - Copy `access_token` from response
   - Paste in Bearer field
   - Click "Authorize"
4. Navigate to **"⚙️ Settings"** → **POST /api/settings/api-keys**
5. Click **"Try it out"**
6. Request body:
   ```json
   {
     "name": "Production Widget",
     "scopes": ["search", "click"]
   }
   ```
7. Click **"Execute"**
8. **Copy the `key` from response** (starts with `nxr_live_...`)
9. ⚠️ **SAVE IT NOW** - shown only once!

### **Use in Widget:**

```html
<script async src="https://cdn.nexora.ai/widget.js"></script>
<div
  id="nexora-widget"
  data-api-key="nxr_live_your_key_here"
  data-language="en"
></div>
```

### **Key Format:**
```
nxr_live_a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6
├─────┘ └──────────────────────────────┘
│       └─ Random 32 chars
└─ Prefix (live = production)
```

### **Security:**
- **Stored as:** bcrypt hash (like password)
- **Full key shown:** Only at creation
- **List keys:** Shows only prefix (`nxr_live_a1b2c3d4...`)
- **Can revoke:** DELETE `/api/settings/api-keys/{id}`

### **Two Types:**
- `nxr_live_...` - Production (your website)
- `nxr_test_...` - Development/testing

---

## **Summary**

### **1. Server Header Suppressed** ✅
```bash
# Test:
curl -I http://localhost:8000/health | grep server
# Output: server:  (empty)
```

### **2. OpenAPI.json Explained** ✅
- **What:** Machine-readable API spec (JSON)
- **Powers:** Swagger UI + ReDoc
- **Use for:** Testing (/api-docs), Docs (/api-reference), SDK generation

### **3. How to Get API Key** ✅
```
Login → POST /api/settings/api-keys → Copy key → Use in widget
```

---

## **Quick Reference**

| Need | URL | Method |
|------|-----|--------|
| Test APIs interactively | http://localhost:8000/api-docs | Browser |
| Read documentation | http://localhost:8000/api-reference | Browser |
| Generate SDK | http://localhost:8000/openapi.json | CLI tool |
| Get API key | POST /api/settings/api-keys | cURL/Swagger |
| Use API key | POST /v1/search | Header: X-API-Key |

---

## **Full Guides Created:**

1. **[API_EXPLANATION.md](./API_EXPLANATION.md)** - Deep dive into OpenAPI, Swagger, ReDoc
2. **[HOW_TO_GET_API_KEY.md](./HOW_TO_GET_API_KEY.md)** - Complete guide with examples
3. **[CHANGES_APPLIED.md](./CHANGES_APPLIED.md)** - Summary of all fixes

**All questions answered!** 🎉

