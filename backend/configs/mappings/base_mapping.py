"""
Base mapping class - Abstract base for insurance type mappings
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional


class BaseInsuranceMapping(ABC):
    """
    Abstract base class for insurance type column mappings
    Defines common fields and structure that all insurance types must have
    
    Design Pattern: Template Method Pattern
    - Define skeleton of algorithm in base class
    - Let subclasses override specific steps
    """
    
    # ==================== COMMON FIELDS (All insurance types have these) ====================
    COMMON_DB_FIELDS = {
        # Contract info - REQUIRED for all types
        'contractId': str,           # Số hợp đồng / Số GCN / Mã tờ khai
        'majorName': str,            # Sản phẩm (loại BH)
        'companyProviderName': str,  # Đối tác nhà BH
        
        # Program & Sale
        'programName': str,          # Chương trình
        'saleId': str,               # Code sale / Tên sale
        'channelId': str,            # Channel
        'paymentMethod': str,        # Hình thức thanh toán
        
        # Financial
        'feeInsurance': float,       # Phí bảo hiểm / Tổng phí
        
        # Metadata
        'modifiedAt': str,           # Ngày update / cập nhật
        'row_number': int,           # STT
    }
    
    # Business keys for duplicate checking (4-key combination)
    BUSINESS_KEYS = ['contractId', 'name', 'majorName', 'companyProviderName']
    
    # Required fields for basic validation
    BASE_REQUIRED_FIELDS = ['contractId', 'majorName', 'companyProviderName']
    
    def __init__(self):
        """Initialize mapping configuration"""
        self._column_mapping: Optional[Dict[str, str]] = None
        self._insurance_type: Optional[str] = None
    
    @property
    def column_mapping(self) -> Dict[str, str]:
        """Lazy load column mapping"""
        if self._column_mapping is None:
            self._column_mapping = self._build_column_mapping()
        return self._column_mapping
    
    @property
    def insurance_type(self) -> str:
        """Get insurance type identifier"""
        if self._insurance_type is None:
            self._insurance_type = self.get_insurance_type()
        return self._insurance_type
    
    def _build_column_mapping(self) -> Dict[str, str]:
        """
        Build complete column mapping by merging common and specific mappings
        
        Returns:
            Complete Excel column to database field mapping
        """
        mapping = {}
        mapping.update(self.get_common_column_mapping())
        mapping.update(self.get_specific_column_mapping())
        return mapping
    
    # ==================== ABSTRACT METHODS (Must be implemented) ====================
    
    @abstractmethod
    def get_insurance_type(self) -> str:
        """
        Get the insurance type identifier
        
        Returns:
            Insurance type string (TRAVEL, VEHICLE, MOTO, MEDICAL_SOCIAL, HEALTH)
        """
        pass
    
    @abstractmethod
    def get_specific_column_mapping(self) -> Dict[str, str]:
        """
        Get Excel column to DB field mapping specific to this insurance type
        
        Returns:
            Dictionary mapping Excel columns (Vietnamese) to database fields
        """
        pass
    
    @abstractmethod
    def get_specific_fields(self) -> List[str]:
        """
        Get database fields specific to this insurance type
        
        Returns:
            List of field names specific to this type
        """
        pass
    
    @abstractmethod
    def get_required_fields(self) -> List[str]:
        """
        Get required fields for this insurance type
        
        Returns:
            List of required field names
        """
        pass
    
    # ==================== COMMON METHODS (Can be overridden) ====================
    
    def get_common_column_mapping(self) -> Dict[str, str]:
        """
        Get common column mappings shared by all insurance types
        Override this if your type has different Vietnamese headers for common fields
        
        Returns:
            Dictionary mapping common Excel columns to database fields
        """
        return {
            'STT': 'row_number',
            'Sản phẩm': 'majorName',
            'Channel': 'channelId',
            'Hình thức thanh toán': 'paymentMethod',
        }
    
    def get_name_field(self) -> str:
        """
        Get the field name used for 'name' in business key
        Some types use 'name', others use 'peopleName'
        
        Returns:
            Field name for person's name
        """
        return 'name'
    
    @classmethod
    def get_file_keywords(cls) -> List[str]:
        """
        Get filename keywords that identify this insurance type
        Used for auto-detection from filename
        
        Returns:
            List of keywords to match in filename (case-insensitive)
        """
        return []
    
    # ==================== UTILITY METHODS ====================
    
    def get_all_db_fields(self) -> List[str]:
        """
        Get all database fields for this insurance type
        
        Returns:
            List of all field names (common + specific)
        """
        common = list(self.COMMON_DB_FIELDS.keys())
        specific = self.get_specific_fields()
        return list(set(common + specific))
    
    def get_business_key_values(self, record: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract business key values from record for duplicate checking
        
        Args:
            record: Dictionary with database field names
            
        Returns:
            Dictionary with business key fields
        """
        name_field = self.get_name_field()
        return {
            'contractId': record.get('contractId'),
            'name': record.get('name') or record.get(name_field),
            'majorName': record.get('majorName'),
            'companyProviderName': record.get('companyProviderName')
        }
    
    def validate_required_fields(self, record: Dict[str, Any]) -> tuple[bool, str]:
        """
        Validate that all required fields are present and not empty
        
        Args:
            record: Dictionary with database field names
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check base required fields
        for field in self.BASE_REQUIRED_FIELDS:
            value = record.get(field)
            if not value or (isinstance(value, str) and not value.strip()):
                return False, f"Required field '{field}' is missing or empty"
        
        # Check type-specific required fields
        for field in self.get_required_fields():
            value = record.get(field)
            if not value or (isinstance(value, str) and not value.strip()):
                return False, f"Required field '{field}' is missing or empty"
        
        # Check name field (could be 'name' or 'peopleName')
        name_field = self.get_name_field()
        name_value = record.get('name') or record.get(name_field)
        if not name_value or (isinstance(name_value, str) and not name_value.strip()):
            return False, f"Name field is missing or empty"
        
        return True, ""
    
    def map_excel_row(self, row: Dict[str, Any]) -> Dict[str, Any]:
        """
        Map a single Excel row to database fields
        
        Args:
            row: Dictionary with Excel column names as keys
            
        Returns:
            Dictionary with database field names as keys
        """
        mapped_row = {}
        
        for excel_col, db_field in self.column_mapping.items():
            if excel_col in row:
                value = row[excel_col]
                # Clean string values
                if isinstance(value, str):
                    value = value.strip() if value else None
                mapped_row[db_field] = value
        
        # Add insurance type
        mapped_row['insuranceType'] = self.insurance_type
        
        # Ensure 'name' field exists
        if 'name' not in mapped_row or not mapped_row.get('name'):
            name_field = self.get_name_field()
            if name_field in mapped_row:
                mapped_row['name'] = mapped_row[name_field]
        
        return mapped_row
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(type={self.insurance_type})"

