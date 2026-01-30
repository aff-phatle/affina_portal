"""
Vehicle insurance processor implementation
Inherits from IInsuranceProcessor
"""
import pandas as pd
from typing import List
from services.processors.base_processor import IInsuranceProcessor
from models.contract_model import ContractRecord
from configs.mappings.vehicle_mapping import VehicleMapping


class VehicleProcessor(IInsuranceProcessor):
    """
    Processor for Vehicle Insurance (Ô tô)
    
    Processing specifics:
    - Maps 'peopleName' to 'name' for business key
    - Handles vehicle-specific field validations
    """
    
    def __init__(self):
        super().__init__(VehicleMapping())
    
    def pre_process(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Pre-process Vehicle Excel data
        - Remove completely empty rows
        - Handle the blank header column
        """
        # Remove rows where all values are NaN
        df = df.dropna(how='all')
        
        # Reset index
        df = df.reset_index(drop=True)
        
        return df
    
    def post_process(self, records: List[ContractRecord]) -> List[ContractRecord]:
        """
        Post-process Vehicle records
        - Ensure 'name' is populated from 'peopleName'
        """
        for record in records:
            # Ensure name field is set from peopleName
            if not record.name and record.people_name:
                record.name = record.people_name
        
        return records
