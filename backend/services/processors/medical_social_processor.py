"""
Medical-Social insurance processor implementation
Inherits from IInsuranceProcessor
"""
import pandas as pd
from typing import List
from services.processors.base_processor import IInsuranceProcessor
from models.contract_model import ContractRecord
from configs.mappings.medical_social_mapping import MedicalSocialMapping


class MedicalSocialProcessor(IInsuranceProcessor):
    """
    Processor for Medical & Social Insurance (BHYT & BHXH)
    
    Processing specifics:
    - Can contain both Medical (BHYT) and Social (BHXH) records
    - Detects sub-type from 'Loại sản phẩm' column
    - Maps 'peopleName' to 'name' for business key
    """
    
    def __init__(self):
        super().__init__(MedicalSocialMapping())
    
    def pre_process(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Pre-process Medical-Social Excel data
        - Remove completely empty rows
        - Clean up duplicate column suffixes (.1)
        """
        # Remove rows where all values are NaN
        df = df.dropna(how='all')
        
        # Reset index
        df = df.reset_index(drop=True)
        
        return df
    
    def post_process(self, records: List[ContractRecord]) -> List[ContractRecord]:
        """
        Post-process Medical-Social records
        - Ensure 'name' is populated from 'peopleName'
        - Could detect MEDICAL vs SOCIAL sub-type
        """
        for record in records:
            # Ensure name field is set from peopleName
            if not record.name and record.people_name:
                record.name = record.people_name
        
        return records
