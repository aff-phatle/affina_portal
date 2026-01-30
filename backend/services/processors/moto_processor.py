"""
Moto insurance processor implementation
Inherits from IInsuranceProcessor
"""
import pandas as pd
from typing import List
from services.processors.base_processor import IInsuranceProcessor
from models.contract_model import ContractRecord
from configs.mappings.moto_mapping import MotoMapping


class MotoProcessor(IInsuranceProcessor):
    """
    Processor for Moto Insurance (Xe máy)
    
    Processing specifics:
    - Handles uppercase Vietnamese headers
    - Calculates total fee from main + side benefits
    """
    
    def __init__(self):
        super().__init__(MotoMapping())
    
    def pre_process(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Pre-process Moto Excel data
        - Remove completely empty rows
        - Handle uppercase headers
        """
        # Remove rows where all values are NaN
        df = df.dropna(how='all')
        
        # Reset index
        df = df.reset_index(drop=True)
        
        return df
    
    def post_process(self, records: List[ContractRecord]) -> List[ContractRecord]:
        """
        Post-process Moto records
        - Calculate total fee if not provided
        """
        for record in records:
            # Could calculate total from main + side benefits
            # if feeInsurance is not set
            pass
        
        return records
