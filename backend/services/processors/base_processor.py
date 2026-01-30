"""
Base processor interface - Abstract base for insurance type processors
Design Pattern: Strategy Pattern + Template Method Pattern
"""
from abc import ABC, abstractmethod
from typing import List, Tuple, Dict, Any, Optional
import pandas as pd
from models.contract_model import ContractRecord
from configs.mappings.base_mapping import BaseInsuranceMapping


class IInsuranceProcessor(ABC):
    """
    Interface/Abstract Base Class for insurance type processors
    
    Design Patterns Used:
    - Strategy Pattern: Different processing strategies for different insurance types
    - Template Method: process_file() defines the algorithm skeleton
    
    How to extend:
    1. Create new mapping class inheriting from BaseInsuranceMapping
    2. Create new processor class inheriting from IInsuranceProcessor
    3. Register in ProcessorFactory
    """
    
    def __init__(self, mapping: BaseInsuranceMapping):
        """
        Initialize processor with mapping configuration
        
        Args:
            mapping: Insurance type mapping instance
        """
        self._mapping = mapping
        self._insurance_type = mapping.insurance_type
    
    @property
    def mapping(self) -> BaseInsuranceMapping:
        """Get mapping configuration"""
        return self._mapping
    
    @property
    def insurance_type(self) -> str:
        """Get insurance type identifier"""
        return self._insurance_type
    
    # ==================== ABSTRACT METHODS (Must be implemented) ====================
    
    @abstractmethod
    def pre_process(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Pre-process DataFrame before transformation
        Override for type-specific preprocessing (e.g., clean headers, remove empty rows)
        
        Args:
            df: Raw DataFrame from Excel
            
        Returns:
            Preprocessed DataFrame
        """
        pass
    
    @abstractmethod
    def post_process(self, records: List[ContractRecord]) -> List[ContractRecord]:
        """
        Post-process records after transformation
        Override for type-specific post-processing (e.g., derived fields)
        
        Args:
            records: List of ContractRecord
            
        Returns:
            Post-processed list of ContractRecord
        """
        pass
    
    # ==================== TEMPLATE METHODS (Common implementation) ====================
    
    def parse_excel(self, file_path: str) -> pd.DataFrame:
        """
        Parse Excel file and return DataFrame
        
        Args:
            file_path: Path to Excel file
            
        Returns:
            Parsed DataFrame with columns renamed according to mapping
        """
        # Read Excel file
        df = pd.read_excel(file_path)
        
        # Rename columns using mapping
        df = df.rename(columns=self.mapping.column_mapping)
        
        return df
    
    def transform_records(self, df: pd.DataFrame) -> List[ContractRecord]:
        """
        Transform DataFrame to ContractRecord objects
        
        Args:
            df: Parsed DataFrame
            
        Returns:
            List of ContractRecord objects
        """
        records = []
        
        for _, row in df.iterrows():
            # Convert row to dictionary and clean NaN values
            row_dict = {}
            for col, value in row.items():
                if pd.notna(value):
                    # Clean string values
                    if isinstance(value, str):
                        value = value.strip() if value else None
                    row_dict[col] = value
            
            # Add insurance type
            row_dict['insuranceType'] = self.insurance_type
            
            # Ensure 'name' field exists
            name_field = self.mapping.get_name_field()
            if 'name' not in row_dict or not row_dict.get('name'):
                if name_field in row_dict:
                    row_dict['name'] = row_dict[name_field]
            
            # Create ContractRecord
            record = ContractRecord(row_dict)
            records.append(record)
        
        return records
    
    def validate_records(
        self, 
        records: List[ContractRecord]
    ) -> Tuple[List[ContractRecord], List[str]]:
        """
        Validate records using mapping's validation rules
        
        Args:
            records: List of ContractRecord to validate
            
        Returns:
            Tuple of (valid_records, error_messages)
        """
        valid_records = []
        errors = []
        
        for idx, record in enumerate(records, start=1):
            # Use model's validate method
            is_valid, error_msg = record.validate()
            
            if is_valid:
                # Additional mapping-level validation
                record_dict = record.to_dict()
                is_valid, error_msg = self.mapping.validate_required_fields(record_dict)
            
            if is_valid:
                valid_records.append(record)
            else:
                errors.append(f"Row {idx}: {error_msg}")
        
        return valid_records, errors
    
    def process_file(
        self, 
        file_path: str
    ) -> Tuple[List[ContractRecord], List[str]]:
        """
        Complete processing workflow using Template Method Pattern
        
        Algorithm skeleton:
        1. Parse Excel file
        2. Pre-process DataFrame (type-specific)
        3. Transform to ContractRecord objects
        4. Post-process records (type-specific)
        5. Validate records
        
        Args:
            file_path: Path to Excel file
            
        Returns:
            Tuple of (valid_records, errors)
        """
        # Step 1: Parse Excel
        df = self.parse_excel(file_path)
        
        # Step 2: Pre-process (type-specific hook)
        df = self.pre_process(df)
        
        # Step 3: Transform to records
        records = self.transform_records(df)
        
        # Step 4: Post-process (type-specific hook)
        records = self.post_process(records)
        
        # Step 5: Validate
        valid_records, errors = self.validate_records(records)
        
        return valid_records, errors
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(type={self.insurance_type})"
