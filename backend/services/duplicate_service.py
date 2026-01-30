"""
Duplicate checking service
"""
from typing import List, Tuple
from models.contract_model import ContractRecord
from repositories.contract_repository import ContractRepository


class DuplicateService:
    """Service for checking duplicate records"""
    
    def __init__(self, repository: ContractRepository):
        """
        Initialize service with repository
        
        Args:
            repository: ContractRepository instance
        """
        self.repository = repository
    
    def filter_duplicates(
        self, 
        records: List[ContractRecord]
    ) -> Tuple[List[ContractRecord], List[ContractRecord]]:
        """
        Filter records into new and duplicate lists
        
        Args:
            records: List of ContractRecord to check
            
        Returns:
            Tuple of (new_records, duplicate_records)
        """
        new_records = []
        duplicate_records = []
        
        for record in records:
            is_duplicate = self.repository.check_duplicate(record)
            
            if is_duplicate:
                duplicate_records.append(record)
            else:
                new_records.append(record)
        
        return new_records, duplicate_records
    
    def get_duplicate_summary(
        self,
        total_count: int,
        new_count: int,
        duplicate_count: int
    ) -> dict:
        """
        Generate summary of duplicate checking results
        
        Args:
            total_count: Total records processed
            new_count: Number of new records
            duplicate_count: Number of duplicate records
            
        Returns:
            Dictionary with summary information
        """
        return {
            "total": total_count,
            "new": new_count,
            "duplicates": duplicate_count,
            "duplicate_rate": f"{(duplicate_count / total_count * 100):.2f}%" if total_count > 0 else "0%"
        }
