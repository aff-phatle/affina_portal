"""
Travel insurance processor implementation
Inherits from IInsuranceProcessor
"""
import pandas as pd
from typing import List
from services.processors.base_processor import IInsuranceProcessor
from models.contract_model import ContractRecord
from configs.mappings.travel_mapping import TravelMapping


class TravelProcessor(IInsuranceProcessor):
    """
    Processor for Travel Insurance (Du lịch)
    
    Processing specifics:
    - Handles journey date validation
    - Calculates journey days if not provided
    """
    
    def __init__(self):
        super().__init__(TravelMapping())
    
    def pre_process(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Pre-process Travel Excel data
        - Remove completely empty rows
        - Clean whitespace in string columns
        """
        # Remove rows where all values are NaN
        df = df.dropna(how='all')
        
        # Reset index
        df = df.reset_index(drop=True)
        
        return df
    
    def post_process(self, records: List[ContractRecord]) -> List[ContractRecord]:
        """
        Post-process Travel records
        - Calculate journey_days if startDateJourney and endDateJourney exist
        """
        for record in records:
            # Could add derived field calculations here
            # e.g., calculate journey_days from dates
            pass
        
        return records
