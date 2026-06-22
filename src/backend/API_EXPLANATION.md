# 📖 **API Documentation Explanation**

## **What is `/openapi.json`?**

### **OpenAPI Specification (OAS)**
`/openapi.json` is the **machine-readable API definition** in OpenAPI 3.0 format (formerly Swagger).

**Think of it as:**
- The "source code" for your API documentation
- A structured JSON file describing every endpoint, request/response, authentication, etc.
- What Swagger UI and ReDoc read to generate the interactive docs

### **Example:**
```json
{
  "openapi": "3.0.0",
  "info": {
    "title": "Nexora API",
    "version": "1.0.0"
  },
  "paths": {
    "/api/auth/login": {
      "post": {
        "summary": "Login",
        "requestBody": {...},
        "responses": {...}
      }
    }
  }
}
```

---

## **How API Documentation Works**

```
┌─────────────────────────────────────────────────────────┐
│  FastAPI generates /openapi.json automatically          │
│  (describes all endpoints, models, security)            │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ├─────────────────┐
                       │                 │
                       ▼                 ▼
          ┌────────────────────┐  ┌──────────────────┐
          │  Swagger UI        │  │  ReDoc           │
          │  /api-docs         │  │  /api-reference  │
          │                    │  │                  │
          │  Reads openapi.json│  │  Reads same JSON │
          │  Renders interactive│  │  Renders clean   │
          │  testing UI        │  │  reference docs  │
          └────────────────────┘  └──────────────────┘
```

---

## **Why Three URLs?**

### **1. `/openapi.json`** (Machine-Readable)
**Purpose:** Raw API specification  
**For:** Tools, SDKs, code generators  
**Format:** JSON

**Use Cases:**
- Generate client SDKs (TypeScript, Python, Java)
- Import into Postman/Insomnia
- API testing tools
- CI/CD validation

**Example:**
```bash
curl http://localhost:8000/openapi.json > nexora-api.json
```

---

### **2. `/api-docs`** (Interactive Testing - Swagger UI)
**Purpose:** Human-readable, interactive API docs  
**For:** Developers testing the API  
**Features:**
- ✅ Try endpoints directly in browser
- ✅ "Authorize" button for JWT/API keys
- ✅ See request/response examples
- ✅ Copy cURL commands

**Best For:**
- Testing endpoints manually
- Exploring the API
- Quick prototyping
- Debugging

**Screenshot:**
```
┌────────────────────────────────────────────┐
│  Nexora API            [Authorize] 🔓     │
├────────────────────────────────────────────┤
│  🔐 Authentication                         │
│    POST /api/auth/signup                   │
│    POST /api/auth/login    [Try it out]   │
│                                            │
│  📊 Analytics                              │
│    GET /api/analytics/overview 🔒          │
└────────────────────────────────────────────┘
```

---

### **3. `/api-reference`** (Documentation - ReDoc)
**Purpose:** Clean, readable API reference  
**For:** API consumers, documentation readers  
**Features:**
- ✅ Clean layout for reading
- ✅ Searchable
- ✅ Collapsible sections
- ✅ Download OpenAPI spec button

**Best For:**
- Reference documentation
- Public API docs
- Embedding in docs site
- Sharing with frontend teams

---

## **How to Use Each**

### **For Testing (Developers):**
**Use:** http://localhost:8000/api-docs

**Workflow:**
1. Open Swagger UI
2. Click "Authorize" (top-right)
3. Test `/api/auth/signup` to create account
4. Copy `access_token` from response
5. Paste in "BearerAuth" field → Authorize
6. Now test any authenticated endpoint

---

### **For Documentation (Teams):**
**Use:** http://localhost:8000/api-reference

**Workflow:**
1. Share URL with frontend team
2. They read endpoint descriptions
3. See request/response schemas
4. Understand authentication flow

---

### **For Automation (CI/CD, Code Gen):**
**Use:** http://localhost:8000/openapi.json

**Examples:**

**Generate TypeScript SDK:**
```bash
npx @openapitools/openapi-generator-cli generate \
  -i http://localhost:8000/openapi.json \
  -g typescript-axios \
  -o ./sdk
```

**Generate Python client:**
```bash
openapi-python-client generate \
  --url http://localhost:8000/openapi.json
```

**Import to Postman:**
1. Postman → Import
2. Paste: http://localhost:8000/openapi.json
3. All 34 endpoints imported as collection

---

## **Security Note**

### **Should `/openapi.json` be public?**

**Development:** ✅ Yes - needed for Swagger UI  
**Production:** ⚠️ Depends on your policy

**Options:**

1. **Public API (Recommended):**
   - Leave it public if your API is meant to be used by partners
   - Example: Stripe, Twilio, GitHub all have public OpenAPI specs

2. **Private API (Optional):**
   - Protect with authentication if API is internal-only
   ```python
   @app.get("/openapi.json", dependencies=[Depends(get_current_tenant)])
   async def custom_openapi():
       return app.openapi()
   ```

**Current Setup:** Public (accessible without auth)

---

## **Pro Tips**

### **1. Download OpenAPI Spec**
```bash
curl http://localhost:8000/openapi.json > nexora-api.json
```

### **2. Validate OpenAPI Spec**
```bash
npx @apidevtools/swagger-cli validate http://localhost:8000/openapi.json
```

### **3. Generate SDK for Frontend**
```bash
# TypeScript for Next.js dashboard
npx openapi-typescript http://localhost:8000/openapi.json -o types/api.ts
```

### **4. Share with Team**
Just send: http://localhost:8000/api-reference  
(Clean docs, no need to explain)

### **5. Test in Postman**
Import → Link → http://localhost:8000/openapi.json

---

## **Summary**

| URL | What | For Whom | Best Use |
|-----|------|----------|----------|
| `/openapi.json` | Raw JSON spec | Machines, tools | SDK generation, CI/CD |
| `/api-docs` | Swagger UI | Developers | Testing, exploring |
| `/api-reference` | ReDoc | Everyone | Reading, reference |

**Start with:** http://localhost:8000/api-docs (Swagger UI)  
**Share with team:** http://localhost:8000/api-reference (ReDoc)  
**Automate with:** http://localhost:8000/openapi.json (JSON spec)

