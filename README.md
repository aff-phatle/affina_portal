# Affina Portal - Excel Upload & CDC Processing System

Portal web hiện đại để upload và xử lý file Excel cho hệ thống Affina CDC (Change Data Capture).

---

## 📋 Mục Lục

1. [Tổng Quan Hệ Thống](#-tổng-quan-hệ-thống)
2. [Kiến Trúc & Tech Stack](#️-kiến-trúc--tech-stack)
3. [Logic & Flow Xử Lý](#-logic--flow-xử-lý)
4. [Cấu Trúc Database](#-cấu-trúc-database)
5. [Hướng Dẫn Setup](#-hướng-dẫn-setup)
6. [API Endpoints](#-api-endpoints)
7. [Troubleshooting](#-troubleshooting)

---

## 🎯 Tổng Quan Hệ Thống

### Mục Đích
Portal này được xây dựng để:
- **Upload** file Excel chứa dữ liệu hợp đồng bảo hiểm offline
- **Mapping** dữ liệu Excel sang schema database chuẩn
- **Deduplication** kiểm tra và loại bỏ dữ liệu trùng lặp (offline-to-offline)
- **Insert** dữ liệu vào bảng staging `stgContractObjectOffline`

### Loại Bảo Hiểm Được Hỗ Trợ
- ✈️ **TRAVEL** - Bảo hiểm du lịch (Travel.xlsx)
- 🚗 **VEHICLE** - Bảo hiểm ô tô (Vehicle.xlsx)
- 🏍️ **MOTO** - Bảo hiểm xe máy (Moto.xlsx)
- 🏥 **MEDICAL** - Bảo hiểm y tế (BHYT.xlsx)
- 👥 **SOCIAL** - Bảo hiểm xã hội (BHXH.xlsx)
- 💚 **HEALTH** - Bảo hiểm sức khỏe (Health.xlsx)

### Features Chính
- ✅ **React + TypeScript** - Frontend hiện đại với type safety
- ✅ **FastAPI Backend** - High-performance async Python API
- ✅ **Drag & Drop Upload** - Giao diện upload thân thiện
- ✅ **Smart Column Mapping** - Tự động map cột Excel tiếng Việt sang DB fields
- ✅ **Offline Deduplication** - Kiểm tra trùng lặp với 4-key business logic (SQL only)
- ✅ **Docker Ready** - Deploy nhanh với Docker Compose

---

## 🏗️ Kiến Trúc & Tech Stack

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                          USER BROWSER                                │
│                    http://localhost:3000                            │
└───────────────────────────────┬─────────────────────────────────────┘
                                │
                                │ HTTP/HTTPS
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    NGINX (Frontend Container)                        │
│                     - Serve React SPA                               │
│                     - Reverse proxy to backend                       │
│                     Port: 3000 → 80                                 │
└───────────────────────────────┬─────────────────────────────────────┘
                                │
                                │ API Calls
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                  FastAPI Backend Container                           │
│                     Port: 8000                                      │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │  main.py - API Routes                                      │    │
│  │    POST /api/upload/excel                                  │    │
│  └────────────────┬───────────────────────────────────────────┘    │
│                   │                                                 │
│  ┌────────────────▼───────────────────────────────────────────┐    │
│  │  ExcelProcessor Service                                     │    │
│  │    - detect_insurance_type()                               │    │
│  │    - map_excel_to_db()                                     │    │
│  │    - validate_records()                                    │    │
│  │    - insert_to_offline_table()                             │    │
│  └────────────────┬───────────────────────────────────────────┘    │
│                   │                                                 │
│  ┌────────────────▼───────────────────────────────────────────┐    │
│  │  Excel Mapping Config                                       │    │
│  │    TRAVEL_MAPPING, VEHICLE_MAPPING, MOTO_MAPPING, etc.     │    │
│  └─────────────────────────────────────────────────────────────┘    │
└───────────┬─────────────────────────────────────┬───────────────────┘
            │                                     │
            │ MySQL                               │ Redis (Optional)
            ▼                                     ▼
┌───────────────────────────┐      ┌─────────────────────────────┐
│   MySQL Database          │      │   Redis Cache               │
│   172.16.10.32:3306       │      │   172.17.0.1:6379           │
│                           │      │                             │
│   affina_staging DB       │      │   Online Deduplication      │
│   - stgContractObject     │      │   Cache (4-key hash)        │
│     Offline               │      │                             │
│   - stgContract           │      │   Key Format:               │
│   - stgContractObject     │      │   contract:{contractId}:    │
│     Travel                │      │   {name}:{major}:{provider} │
│   - stgContractObject     │      │                             │
│     Vehicle               │      └─────────────────────────────┘
│   - stgContractObject     │
│     Moto                  │
│   - ... (other tables)    │
└───────────────────────────┘
```

### Tech Stack Chi Tiết

**Frontend:**
- **React 18** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool & dev server
- **Axios** - HTTP client
- **React Dropzone** - Drag & drop file upload
- **NGINX** - Web server trong Docker

**Backend:**
- **FastAPI** - Modern Python web framework
- **Pandas** - Excel/DataFrame processing
- **mysql-connector-python** - MySQL driver
- **python-dotenv** - Environment config
- **Uvicorn** - ASGI server

**Infrastructure:**
- **Docker & Docker Compose** - Containerization
- **MySQL 8.0** - Primary database

---

## 🔄 Logic & Flow Xử Lý

### 1. Upload Flow (End-to-End)

```
User Action                Backend Processing                  Database
─────────────────────────────────────────────────────────────────────────
                                                                
1. Chọn loại BH         →   Detect insurance type
   (TRAVEL/VEHICLE...)      - Từ dropdown user
                            - Hoặc auto-detect từ filename
                                                                
2. Drop/Select Excel    →   Validate file extension
   File                     - .xlsx, .xls only
                                                                
3. Click Upload         →   Save to temp file
                            (/tmp/tmpXXXX.xlsx)
                                                                
                        →   Read Excel with Pandas
                            df = pd.read_excel(tmp_path)
                                                                
                        →   Map Columns (ExcelProcessor)
                            - TRAVEL_MAPPING
                            - VEHICLE_MAPPING
                            - MOTO_MAPPING
                            - MEDICAL_SOCIAL_MAPPING
                            - HEALTH_MAPPING
                            
                            Ví dụ:
                            "Họ Và Tên" → "name"
                            "Số hợp đồng" → "contractId"
                            "Ngày đi" → "startDateJourney"
                                                                
                        →   Transform Data
                            - Parse dates (DD/MM/YYYY → YYYY-MM-DD)
                            - Parse numbers (remove commas)
                            - Convert gender (Nam/Nữ → 1/0)
                            - Convert relationships
                                                                
                        →   Validate Records
                            - Check required fields:
                              * contractId (bắt buộc)
                              * name/peopleName (bắt buộc)
                              * majorName (bắt buộc)
                              * companyProviderName (bắt buộc)
                                                                
                        →   Deduplication (Option C)
                            4-Key Business Logic:
                            - contractId
                            - name (or peopleName)
                            - majorName
                            - companyProviderName
                            
                            Query:                          →   Check stgContractObjectOffline
                            SELECT offline_id                   WHERE contractId = ?
                            FROM stgContractObjectOffline         AND name = ?
                            WHERE contractId = %s                 AND majorName = ?
                              AND name = %s                       AND companyProviderName = ?
                              AND majorName = %s
                              AND companyProviderName = %s
                            
                            If exists → Mark as DUPLICATE
                            If not    → Add to INSERT queue
                                                                
                        →   Insert to Database              →   INSERT INTO 
                            - Only non-duplicate records        stgContractObjectOffline
                            - Filter valid DB columns           (contractId, name, ...)
                            - Batch insert                      VALUES (?, ?, ...)
                                                                
                        →   Return Response
4. View Result          ←   {
                              "status": "success",
                              "records_processed": 100,
                              "records_inserted": 85,
                              "duplicates_found": 15,
                              "invalid_records": 0,
                              "duplicate_contract_ids": [...]
                            }
```

### 2. Deduplication Logic (Option C - Offline Only)

**Business Keys (4 trường):**
```python
duplicate_check = (
    contractId == existing_contractId AND
    name == existing_name AND
    majorName == existing_majorName AND
    companyProviderName == existing_companyProviderName
)
```

**Ví dụ:**
```
Record A:
  contractId: "CT001"
  name: "Nguyễn Văn A"
  majorName: "Bảo hiểm du lịch"
  companyProviderName: "VNI"
  
Record B (trong DB):
  contractId: "CT001"
  name: "Nguyễn Văn A"
  majorName: "Bảo hiểm du lịch"
  companyProviderName: "VNI"
  
→ DUPLICATE (4/4 keys match) → Skip insert
```

**Flow:**
```python
def check_offline_duplicates(records, db_config):
    duplicates = []
    to_insert = []
    
    for record in records:
        # Check against stgContractObjectOffline only
        query = """
            SELECT offline_id FROM stgContractObjectOffline 
            WHERE contractId = %s 
              AND name = %s
              AND majorName = %s 
              AND companyProviderName = %s
        """
        
        if exists:
            duplicates.append(record)
        else:
            to_insert.append(record)
    
    return duplicates, to_insert
```

### 3. Excel Column Mapping

Mỗi loại bảo hiểm có mapping riêng từ cột tiếng Việt sang database fields:

**TRAVEL Example:**
```python
TRAVEL_MAPPING = {
    'Họ Và Tên': 'name',
    'Ngày sinh': 'dob',
    'CCCD/CMND/Pasport ID': 'license',
    'Ngày đi': 'startDateJourney',
    'Ngày về': 'endDateJourney',
    'Nơi đến': 'destination_text',
    'Gói tham gia': 'packageName',
    'Plan tham gia': 'programName',
    'Phí bảo hiểm': 'feeInsurance',
    'Số hợp đồng': 'contractId',
    'Đối tác nhà BH': 'companyProviderName',
    'Sản phẩm': 'majorName',
    ...
}
```

**VEHICLE Example:**
```python
VEHICLE_MAPPING = {
    'Tên khách hàng': 'peopleName',
    'Số điện thoại': 'peoplePhone',
    'Biển số': 'licensePlate',
    'Số Khung': 'chassisNumber',
    'Số Máy': 'engineNumber',
    'Số GCN': 'contractId',
    'Chương trình': 'programName',
    'Đối tác nhà bảo hiểm': 'companyProviderName',
    'Sản phẩm': 'majorName',
    ...
}
```

### 4. Data Transformation

**Date Parsing:**
```python
Input: "25/01/2026" (DD/MM/YYYY)
Output: "2026-01-25" (YYYY-MM-DD for MySQL)
```

**Number Parsing:**
```python
Input: "1,500,000"
Output: 1500000.0 (float)
```

**Gender Conversion:**
```python
Input: "Nam" → Output: 1
Input: "Nữ"  → Output: 0
```

**Relationship Mapping:**
```python
"Bản thân" → 1
"Vợ/Chồng" → 2
"Con"      → 3
```

---

## 💾 Cấu Trúc Database

### Bảng Chính: `stgContractObjectOffline`

```sql
CREATE TABLE stgContractObjectOffline (
    offline_id INT AUTO_INCREMENT PRIMARY KEY,
    
    -- Contract Info
    contractId VARCHAR(100),
    contractObjectId VARCHAR(100),
    insuranceType ENUM('TRAVEL', 'VEHICLE', 'MOTO', 'SOCIAL', 'MEDICAL', 'HEALTH'),
    
    -- Business Keys (Deduplication)
    name VARCHAR(200),           -- or peopleName
    majorName VARCHAR(200),      -- Loại BH
    companyProviderName VARCHAR(200),  -- Nhà BH
    
    -- Person Info
    peopleName VARCHAR(200),
    dob DATE,
    gender INT,
    license VARCHAR(50),
    phone VARCHAR(20),
    email VARCHAR(100),
    address TEXT,
    
    -- Vehicle Info (VEHICLE/MOTO)
    licensePlates VARCHAR(50),
    chassisNumber VARCHAR(50),
    engineNumber VARCHAR(50),
    seatNumber INT,
    
    -- Journey Info (TRAVEL)
    startDateJourney DATE,
    endDateJourney DATE,
    destination VARCHAR(100),
    domesticOrInternational ENUM('domestic', 'international'),
    
    -- Program Info
    programName VARCHAR(200),
    packageName VARCHAR(200),
    feeInsurance DECIMAL(15,2),
    
    -- Timestamps
    createdAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    createdBy VARCHAR(100),
    modifiedAt TIMESTAMP,
    modifiedBy VARCHAR(100),
    
    -- ... (150+ columns total)
    
    INDEX idx_business_keys (contractId, name, majorName, companyProviderName),
    INDEX idx_contract (contractId),
    INDEX idx_insurance_type (insuranceType)
);
```

### Các Bảng Liên Quan

1. **stgContract** - Thông tin hợp đồng chính
2. **stgContractObjectTravel** - Chi tiết BH du lịch (online)
3. **stgContractObjectVehicle** - Chi tiết BH ô tô (online)
4. **stgContractObjectMoto** - Chi tiết BH xe máy (online)
5. **stgContractObjectHealth** - Chi tiết BH sức khỏe (online)

---

## 🚀 Hướng Dẫn Setup

### Option 1: Docker (Production - Recommended)

```bash
# Build and start all services
bash start.sh

# Access portal
# Frontend: http://localhost:3000
# Backend:  http://localhost:8000
# API Docs: http://localhost:8000/docs

# Stop services
bash stop.sh
```

### Option 2: Local Development

```bash
# Start dev servers (hot reload)
bash dev.sh

# Frontend: http://localhost:5173 (Vite dev server)
# Backend:  http://localhost:8000
```

### Option 3: Manual Setup

**Backend:**
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cat > .env << EOF
DB_HOST=172.16.10.32
DB_USER=aff_admin
DB_PASSWORD=affina_poOB7G9A51
DB_NAME=affina_staging
DB_PORT=3306

DEBUG=true
EOF

# Run dev server
uvicorn main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend

# Install dependencies
npm install

# Run dev server
npm run dev
```

### Environment Variables

```env
# Backend .env
DB_HOST=172.16.10.32
DB_USER=aff_admin
DB_PASSWORD=affina_poOB7G9A51
DB_NAME=affina_staging
DB_PORT=3306

DEBUG=true
```

---

## 📡 API Endpoints

### 1. Health Check

```http
GET /health
GET /api/health/
```

**Response:**
```json
{
  "status": "healthy"
}
```

### 2. Upload Excel File (Main Endpoint)

```http
POST /api/upload/excel
Content-Type: multipart/form-data
```

**Parameters:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `file` | File | ✅ | Excel file (.xlsx, .xls) |
| `insurance_type` | String | ⚠️ | TRAVEL, VEHICLE, MOTO, SOCIAL, MEDICAL, HEALTH<br>(Optional - auto-detect từ filename) |
| `enable_dedup` | Boolean | ❌ | Enable deduplication (default: true) |

**Success Response (200):**
```json
{
  "status": "success",
  "message": "Data uploaded successfully",
  "upload_id": "upload_1737876543_travel",
  "filename": "Travel.xlsx",
  "insurance_type": "TRAVEL",
  "records_processed": 100,
  "records_inserted": 85,
  "duplicates_found": 15,
  "invalid_records": 0,
  "duplicate_contract_ids": [
    "CT001", "CT005", "CT012"
  ]
}
```

**Error Response (400/500):**
```json
{
  "status": "error",
  "message": "Error description",
  "detail": "Detailed error message"
}
```

### 3. API Documentation (Auto-generated)

```
Swagger UI: http://localhost:8000/docs
ReDoc:      http://localhost:8000/redoc
```

---

## 📦 Project Structure

```
affina_portal_cdc/
├── backend/                      # FastAPI Backend
│   ├── app/
│   │   ├── __init__.py
│   │   ├── models/              # Database models (if using ORM)
│   │   ├── routes/              # API routes (currently in main.py)
│   │   ├── services/
│   │   │   ├── excel_processor.py        # Core Excel processing logic
│   │   │   ├── excel_mapping_config.py   # Column mappings
│   │   │   └── redis_cache_builder.py    # Redis cache management
│   │   └── utils/               # Helper functions
│   ├── main.py                  # FastAPI application
│   ├── requirements.txt         # Python dependencies
│   ├── Dockerfile              # Backend container
│   └── uploads/                # Upload directory (temp)
│
├── frontend/                    # React Frontend
│   ├── public/
│   │   └── logo_affina.png     # Logo
│   ├── src/
│   │   ├── components/
│   │   │   ├── UploadForm.tsx  # Main upload component
│   │   │   └── UploadForm.css
│   │   ├── services/
│   │   │   └── api.ts          # API client (Axios)
│   │   ├── types/
│   │   │   └── index.ts        # TypeScript types
│   │   ├── App.tsx             # Main app
│   │   ├── App.css
│   │   ├── main.tsx            # Entry point
│   │   └── index.css
│   ├── Dockerfile              # Frontend container (NGINX)
│   ├── nginx.conf              # NGINX config
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
│
├── docs/                        # Documentation
├── docker-compose.yml           # Docker orchestration
├── start.sh                     # Production start script
├── stop.sh                      # Stop script
├── dev.sh                       # Development script
└── README.md                    # This file
```

---

## 🐛 Troubleshooting

### Common Issues

#### 1. Database Connection Failed

**Symptoms:**
```
⚠️  Excel Processor initialization failed: Can't connect to MySQL server
```

**Solutions:**
- Kiểm tra MySQL có chạy: `mysql -h 172.16.10.32 -u aff_admin -p`
- Kiểm tra firewall/network từ container đến MySQL host
- Verify credentials trong `.env` hoặc `docker-compose.yml`
- Test connection: `telnet 172.16.10.32 3306`

#### 2. Upload Failed - Invalid Records

**Symptoms:**
```json
{
  "invalid_records": 10,
  "message": "Missing required fields"
}
```

**Solutions:**
- Kiểm tra Excel có đủ 4 trường bắt buộc:
  - `contractId`
  - `name` (hoặc `peopleName`)
  - `majorName`
  - `companyProviderName`
- Đảm bảo headers Excel khớp với mapping config
- Check logs: `docker-compose logs backend`

#### 3. All Records Marked as Duplicates

**Symptoms:**
```json
{
  "duplicates_found": 100,
  "records_inserted": 0
}
```

**Solutions:**
- Data đã tồn tại trong `stgContractObjectOffline`
- Clear old data (nếu test):
  ```sql
  DELETE FROM stgContractObjectOffline 
  WHERE createdBy = 'portal_user';
  ```
- Hoặc disable dedup: `enable_dedup=false`

#### 4. Docker Build Failed

**Symptoms:**
```
ERROR: failed to solve: failed to compute cache key
```

**Solutions:**
```bash
# Clear Docker cache
docker system prune -a

# Rebuild
docker-compose build --no-cache
```

#### 5. Frontend Not Loading

**Symptoms:**
- Blank page
- Console errors: `ERR_CONNECTION_REFUSED`

**Solutions:**
- Check backend is running: `curl http://localhost:8000/health`
- Check CORS settings in `main.py`
- Check browser console for errors
- Verify NGINX config in `frontend/nginx.conf`

#### 6. Excel Column Not Mapping

**Symptoms:**
- Data missing in database
- Specific fields always `NULL`

**Solutions:**
- Verify column name trong Excel khớp với mapping:
  - [backend/app/services/excel_mapping_config.py](backend/app/services/excel_mapping_config.py)
- Check for extra spaces hoặc special characters trong header
- Update mapping config nếu cần

---

## 📊 Monitoring & Logs

### View Logs

```bash
# All services
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f frontend

# Last 100 lines
docker-compose logs --tail=100 backend
```

### Database Queries (Monitoring)

```sql
-- Check uploaded records
SELECT 
    insuranceType,
    COUNT(*) as total,
    DATE(createdAt) as upload_date
FROM stgContractObjectOffline
WHERE createdBy = 'portal_user'
GROUP BY insuranceType, DATE(createdAt)
ORDER BY createdAt DESC;

-- Check duplicates
SELECT 
    contractId, 
    name, 
    majorName, 
    companyProviderName,
    COUNT(*) as count
FROM stgContractObjectOffline
GROUP BY contractId, name, majorName, companyProviderName
HAVING count > 1;

-- Recent uploads
SELECT * FROM stgContractObjectOffline
WHERE createdBy = 'portal_user'
ORDER BY createdAt DESC
LIMIT 10;
```

---

## 🔐 Security Notes

- ⚠️ **NEVER commit `.env` files** to git
- ⚠️ **Change default database credentials** in production
- ⚠️ **Use HTTPS** in production (setup SSL/TLS)
- ⚠️ **Implement rate limiting** for upload endpoints
- ⚠️ **Validate file size** (current: no limit)
- ⚠️ **Scan uploaded files** for malware (recommended)
- ⚠️ **Add authentication** (JWT/OAuth) for production

**Recommended Additions:**
```python
# File size limit
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

# Rate limiting
from slowapi import Limiter
limiter = Limiter(key_func=get_remote_address)

@app.post("/api/upload/excel")
@limiter.limit("10/minute")
async def upload_excel_file(...):
    ...
```

---

## 🧪 Testing

### Manual Testing

```bash
# Test upload via curl
curl -X POST http://localhost:8000/api/upload/excel \
  -F "file=@Travel.xlsx" \
  -F "insurance_type=TRAVEL"
```

### Unit Tests (TODO)

```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm test
```

---

## 🚀 Production Deployment

### Pre-deployment Checklist

- [ ] Update database credentials
- [ ] Enable HTTPS/SSL
- [ ] Add authentication/authorization
- [ ] Setup backup for `stgContractObjectOffline`
- [ ] Configure log rotation
- [ ] Add monitoring (Prometheus/Grafana)
- [ ] Test with production data
- [ ] Document runbook for operations team

### Docker Production Config

```yaml
# docker-compose.prod.yml
services:
  backend:
    environment:
      - DEBUG=false
    restart: always
    
  frontend:
    restart: always
```

---

## 🤝 Contributing

1. Create feature branch: `git checkout -b feature/my-feature`
2. Make changes
3. Test thoroughly (local + Docker)
4. Update documentation
5. Submit pull request

---

## 📞 Support

**Development Team:**
- Backend: [Backend Team]
- Frontend: [Frontend Team]
- Database: [DBA Team]

**Issues:**
- Report bugs in issue tracker
- Check logs first: `docker-compose logs`

---

## 📄 License

Internal use only - Affina Insurance Company

---

**Project:** Affina CDC Portal  
**Version:** 1.0.0  
**Last Updated:** January 26, 2026  
**Maintained by:** Affina Development Team
