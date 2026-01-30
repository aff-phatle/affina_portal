# Affina Portal CDC - OOP Architecture Documentation

## 📋 Tổng quan

Project này đã được thiết kế theo hướng **Object-Oriented Programming (OOP)** với các Design Patterns phổ biến để dễ dàng mở rộng khi có sản phẩm bảo hiểm mới.

---

## 🏗️ Kiến trúc tổng thể

```
backend/
├── main.py                     # FastAPI entry point
├── configs/                    # Configuration layer
│   ├── app/                    # Application settings
│   │   └── settings.py
│   ├── database/               # Database configuration
│   │   └── db_config.py
│   └── mappings/               # 🎯 Insurance type mappings (OOP)
│       ├── base_mapping.py     # Abstract Base Class
│       ├── travel_mapping.py
│       ├── vehicle_mapping.py
│       ├── moto_mapping.py
│       ├── medical_social_mapping.py
│       └── health_mapping.py
├── models/                     # Data models
│   └── contract_model.py       # ContractRecord dataclass
├── repositories/               # Data access layer
│   └── contract_repository.py  # Repository Pattern
├── services/                   # Business logic layer
│   ├── excel_service.py        # Factory Pattern
│   ├── duplicate_service.py
│   └── processors/             # 🎯 Processing strategies (OOP)
│       ├── base_processor.py   # Interface + Template Method
│       ├── travel_processor.py
│       ├── vehicle_processor.py
│       ├── moto_processor.py
│       ├── medical_social_processor.py
│       └── health_processor.py
└── routes/                     # API routes
    └── upload_routes.py        # Controller pattern
```

---

## 🎨 Design Patterns sử dụng

### 1. **Inheritance Pattern** (Mappings)

```
                    BaseInsuranceMapping (ABC)
                            │
        ┌───────────┬───────┴───────┬───────────┐
        │           │               │           │
   TravelMapping  VehicleMapping MotoMapping HealthMapping
```

**Mục đích**: Định nghĩa các fields chung và cho phép mỗi loại bảo hiểm override các fields riêng.

```python
class BaseInsuranceMapping(ABC):
    # Common fields cho tất cả loại BH
    COMMON_DB_FIELDS = {
        'contractId': str,
        'majorName': str,
        'companyProviderName': str,
        ...
    }
    
    @abstractmethod
    def get_specific_column_mapping(self) -> Dict[str, str]:
        """Override để định nghĩa mapping riêng cho từng loại BH"""
        pass
```

### 2. **Strategy Pattern + Template Method** (Processors)

```
                  IInsuranceProcessor (ABC)
                          │
       ┌──────────┬───────┴───────┬──────────┐
       │          │               │          │
  TravelProcessor VehicleProcessor MotoProcessor ...
```

**Mục đích**: 
- **Strategy**: Cho phép thay đổi algorithm xử lý theo từng loại BH
- **Template Method**: Định nghĩa skeleton của algorithm, subclass override các bước cụ thể

```python
class IInsuranceProcessor(ABC):
    def process_file(self, file_path: str):  # Template Method
        df = self.parse_excel(file_path)      # Step 1
        df = self.pre_process(df)              # Step 2 - Override
        records = self.transform_records(df)   # Step 3
        records = self.post_process(records)   # Step 4 - Override
        return self.validate_records(records)  # Step 5
    
    @abstractmethod
    def pre_process(self, df): pass   # Must implement
    
    @abstractmethod
    def post_process(self, records): pass  # Must implement
```

### 3. **Factory Pattern** (ExcelService)

```python
class ProcessorFactory:
    _processors = {
        'TRAVEL': TravelProcessor,
        'VEHICLE': VehicleProcessor,
        'MOTO': MotoProcessor,
        ...
    }
    
    @classmethod
    def create_processor(cls, insurance_type: str) -> IInsuranceProcessor:
        processor_class = cls._processors.get(insurance_type)
        return processor_class()
```

**Mục đích**: Encapsulate việc tạo processor, dễ dàng thêm loại BH mới mà không sửa code hiện có.

### 4. **Repository Pattern** (ContractRepository)

```python
class ContractRepository:
    def check_duplicate(self, record: ContractRecord) -> bool: ...
    def insert_record(self, record: ContractRecord) -> bool: ...
    def insert_records_batch(self, records: List[ContractRecord]) -> int: ...
```

**Mục đích**: Tách biệt data access logic khỏi business logic.

---

## 🔄 Flow xử lý Upload

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           UPLOAD FLOW                                        │
└─────────────────────────────────────────────────────────────────────────────┘

[Frontend]                    [Backend]                         [Database]
    │                            │                                   │
    │  POST /api/upload/excel    │                                   │
    │ ─────────────────────────► │                                   │
    │   (file: Excel)            │                                   │
    │                            │                                   │
    │                    ┌───────┴───────┐                           │
    │                    │ UploadController│                          │
    │                    └───────┬───────┘                           │
    │                            │                                   │
    │                            ▼                                   │
    │                    ┌───────────────┐                           │
    │                    │ ExcelService  │                           │
    │                    │   (Factory)   │                           │
    │                    └───────┬───────┘                           │
    │                            │                                   │
    │                            │ detect_insurance_type(filename)   │
    │                            ▼                                   │
    │              ┌─────────────────────────┐                       │
    │              │ ProcessorFactory        │                       │
    │              │ create_processor(type)  │                       │
    │              └───────────┬─────────────┘                       │
    │                          │                                     │
    │                          ▼                                     │
    │         ┌────────────────────────────────┐                     │
    │         │ IInsuranceProcessor (Strategy) │                     │
    │         │  ┌──────────────────────────┐  │                     │
    │         │  │ 1. parse_excel()         │  │                     │
    │         │  │ 2. pre_process()   ◄──── │  │ Override per type   │
    │         │  │ 3. transform_records()   │  │                     │
    │         │  │ 4. post_process()  ◄──── │  │ Override per type   │
    │         │  │ 5. validate_records()    │  │                     │
    │         │  └──────────────────────────┘  │                     │
    │         └───────────────┬────────────────┘                     │
    │                         │                                      │
    │                         ▼                                      │
    │              ┌─────────────────────┐                           │
    │              │ DuplicateService    │                           │
    │              │ filter_duplicates() │                           │
    │              └──────────┬──────────┘                           │
    │                         │                                      │
    │                         ▼                                      │
    │              ┌─────────────────────┐       INSERT              │
    │              │ ContractRepository  │ ────────────────────────► │
    │              │ insert_records_batch│                           │
    │              └─────────────────────┘                           │
    │                         │                                      │
    │ ◄────────────────────────                                      │
    │   {success, inserted, duplicates}                              │
    │                                                                │
```

---

## 📦 Các loại Bảo hiểm được hỗ trợ

| Type | Mapping Class | Processor Class | Keywords |
|------|--------------|-----------------|----------|
| TRAVEL | TravelMapping | TravelProcessor | travel, du_lich |
| VEHICLE | VehicleMapping | VehicleProcessor | vehicle, xe_oto, oto |
| MOTO | MotoMapping | MotoProcessor | moto, xe_may |
| MEDICAL_SOCIAL | MedicalSocialMapping | MedicalSocialProcessor | bhxh, bhyt, social |
| HEALTH | HealthMapping | HealthProcessor | health, suc_khoe |

---

## 🚀 Hướng dẫn thêm loại Bảo hiểm mới

### Bước 1: Tạo Mapping Class

```python
# configs/mappings/new_insurance_mapping.py
from configs.mappings.base_mapping import BaseInsuranceMapping

class NewInsuranceMapping(BaseInsuranceMapping):
    
    def get_insurance_type(self) -> str:
        return "NEW_TYPE"
    
    def get_specific_column_mapping(self) -> Dict[str, str]:
        return {
            "Tên cột Excel 1": "db_field_1",
            "Tên cột Excel 2": "db_field_2",
        }
    
    def get_specific_fields(self) -> List[str]:
        return ["db_field_1", "db_field_2"]
    
    @classmethod
    def get_file_keywords(cls) -> List[str]:
        return ["new_type", "loai_moi"]
```

### Bước 2: Tạo Processor Class

```python
# services/processors/new_insurance_processor.py
from services.processors.base_processor import IInsuranceProcessor
from configs.mappings.new_insurance_mapping import NewInsuranceMapping

class NewInsuranceProcessor(IInsuranceProcessor):
    
    def __init__(self):
        super().__init__(NewInsuranceMapping())
    
    def pre_process(self, df: pd.DataFrame) -> pd.DataFrame:
        # Custom preprocessing logic
        return df
    
    def post_process(self, records: List[ContractRecord]) -> List[ContractRecord]:
        # Custom post-processing logic
        return records
```

### Bước 3: Đăng ký vào Registry

```python
# configs/mappings/__init__.py
from configs.mappings.new_insurance_mapping import NewInsuranceMapping

MAPPING_REGISTRY = {
    ...
    "NEW_TYPE": NewInsuranceMapping,
}

# services/processors/__init__.py
from services.processors.new_insurance_processor import NewInsuranceProcessor

PROCESSOR_REGISTRY = {
    ...
    "NEW_TYPE": NewInsuranceProcessor,
}
```

**Done!** Không cần sửa bất kỳ code nào khác.

---

## 🔌 Frontend Integration

### API Endpoint
```
POST /api/upload/excel
Content-Type: multipart/form-data

Body:
- file: Excel file (.xlsx, .xls)
```

### Response Format
```json
{
  "success": true,
  "message": "Successfully processed Travel_2024.xlsx",
  "filename": "Travel_2024.xlsx",
  "insurance_type": "TRAVEL",
  "total_records": 100,
  "new_records": 95,
  "duplicate_records": 5,
  "inserted_count": 95,
  "errors": []
}
```

### Frontend Components
- **App.tsx**: Main application component
- **UploadForm.tsx**: File upload with drag-drop
- **api.ts**: Axios API service

```typescript
// Frontend gọi API
const response = await uploadExcel(file, insuranceType, onProgress);
```

---

## ✅ Đánh giá OOP Compliance

| Principle | Status | Notes |
|-----------|--------|-------|
| **Single Responsibility** | ✅ | Mỗi class có 1 nhiệm vụ rõ ràng |
| **Open/Closed** | ✅ | Dễ mở rộng, không cần sửa code cũ |
| **Liskov Substitution** | ✅ | Các processor có thể thay thế nhau |
| **Interface Segregation** | ✅ | Interface nhỏ gọn, không thừa method |
| **Dependency Inversion** | ✅ | Phụ thuộc vào abstractions |

### Design Patterns Used
- ✅ **Inheritance** - Mapping classes
- ✅ **Strategy** - Processor classes  
- ✅ **Template Method** - process_file()
- ✅ **Factory** - ProcessorFactory
- ✅ **Repository** - ContractRepository

---

## 📊 Class Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           CLASS DIAGRAM                                      │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────┐        ┌─────────────────────────┐
│  <<abstract>>           │        │  <<abstract>>           │
│  BaseInsuranceMapping   │        │  IInsuranceProcessor    │
├─────────────────────────┤        ├─────────────────────────┤
│ + COMMON_DB_FIELDS      │        │ - _mapping              │
│ + BUSINESS_KEYS         │        │ - _insurance_type       │
├─────────────────────────┤        ├─────────────────────────┤
│ + column_mapping        │◄───────│ + process_file()        │ Template
│ + insurance_type        │  uses  │ + parse_excel()         │ Method
│ + get_insurance_type()  │        │ + transform_records()   │
│ + get_specific_mapping()│        │ + validate_records()    │
│ + get_specific_fields() │        │ + pre_process()    *    │ Abstract
│ + get_file_keywords()   │        │ + post_process()   *    │
└───────────┬─────────────┘        └───────────┬─────────────┘
            │                                  │
    ┌───────┼───────┐                  ┌───────┼───────┐
    │       │       │                  │       │       │
    ▼       ▼       ▼                  ▼       ▼       ▼
┌───────┐┌───────┐┌───────┐      ┌───────┐┌───────┐┌───────┐
│Travel ││Vehicle││ Moto  │      │Travel ││Vehicle││ Moto  │
│Mapping││Mapping││Mapping│      │Process││Process││Process│
└───────┘└───────┘└───────┘      └───────┘└───────┘└───────┘


┌─────────────────────────┐        ┌─────────────────────────┐
│   ProcessorFactory      │        │   ContractRepository    │
├─────────────────────────┤        ├─────────────────────────┤
│ - _processors: Dict     │        │ - db_config             │
│ - _mappings: Dict       │        │ - table_name            │
├─────────────────────────┤        ├─────────────────────────┤
│ + create_processor()    │        │ + check_duplicate()     │
│ + register_processor()  │        │ + insert_record()       │
│ + get_supported_types() │        │ + insert_records_batch()│
└─────────────────────────┘        └─────────────────────────┘
          │                                    ▲
          │ creates                            │ uses
          ▼                                    │
┌─────────────────────────┐                    │
│     ExcelService        │────────────────────┘
├─────────────────────────┤
│ + detect_insurance_type()│
│ + process_excel_file()  │
│ + get_processor()       │
└─────────────────────────┘
```

---

## 🛠️ Tech Stack

- **Backend**: Python 3.13, FastAPI 0.115
- **Frontend**: React 18, TypeScript, Vite
- **Database**: MySQL 8.x
- **ORM**: mysql-connector-python (raw SQL)
- **Excel**: pandas, openpyxl

---

## 📝 Notes

1. **Auto-detection**: Backend tự động detect loại BH từ tên file (keywords)
2. **Duplicate Check**: Dựa trên 4 business keys: contractId, name, majorName, companyProviderName
3. **Batch Insert**: Sử dụng batch insert để tối ưu performance
4. **Error Handling**: Lỗi được collect và trả về trong response

---

*Cập nhật lần cuối: January 2026*
