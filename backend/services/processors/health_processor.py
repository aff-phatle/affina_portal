"""
Health insurance processor implementation
Inherits from IInsuranceProcessor
"""
import pandas as pd
from typing import List
from services.processors.base_processor import IInsuranceProcessor
from models.contract_model import ContractRecord
from configs.mappings.health_mapping import HealthMapping


class HealthProcessor(IInsuranceProcessor):
    """
    Processor for Health Insurance (Sức khỏe)
    
    Processing specifics:
    - Handles multiline Vietnamese headers
    - Has detailed benefit columns (outpatient, dental, maternity, topup)
    - Maps 'peopleName' to 'name' for business key
    """
    
    def __init__(self):
        super().__init__(HealthMapping())
    
    def pre_process(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Pre-process Health Excel data
        - Remove completely empty rows
        - Handle multiline headers (already handled by pandas)
        """
        # Remove rows where all values are NaN
        df = df.dropna(how='all')
        
        # Reset index
        df = df.reset_index(drop=True)
        
        return df
    
    def post_process(self, records: List[ContractRecord]) -> List[ContractRecord]:
        """
        Post-process Health records
        - Ensure 'name' is populated from 'peopleName'
        """
        for record in records:
            # Ensure name field is set from peopleName
            if not record.name and record.people_name:
                record.name = record.people_name
        
        return records
