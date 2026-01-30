"""
Contract repository - handles database operations
"""
from typing import List, Dict, Any, Optional
from models.contract_model import ContractRecord
from configs.database.db_config import DatabaseConfig, DatabaseConnection
from configs.app.settings import app_settings


class ContractRepository:
    """Repository for contract database operations"""
    
    def __init__(self, db_config: DatabaseConfig):
        """
        Initialize repository with database config
        
        Args:
            db_config: Database configuration instance
        """
        self.db_config = db_config
        self.table_name = app_settings.staging_table
    
    def check_duplicate(self, record: ContractRecord) -> bool:
        """
        Check if record exists based on business keys
        
        Args:
            record: ContractRecord to check
            
        Returns:
            True if duplicate exists, False otherwise
        """
        business_keys = record.get_business_keys()
        
        with DatabaseConnection(self.db_config) as db:
            query = f"""
                SELECT COUNT(*) as count 
                FROM {self.table_name}
                WHERE contractId = %s 
                AND name = %s 
                AND majorName = %s 
                AND companyProviderName = %s
            """
            
            db.execute(query, (
                business_keys["contractId"],
                business_keys["name"],
                business_keys["majorName"],
                business_keys["companyProviderName"]
            ))
            
            result = db.fetchone()
            return result["count"] > 0 if result else False
    
    def check_duplicates_batch(self, records: List[ContractRecord]) -> List[bool]:
        """
        Check duplicates for multiple records efficiently
        
        Args:
            records: List of ContractRecord to check
            
        Returns:
            List of boolean indicating duplicate status for each record
        """
        if not records:
            return []
        
        results = []
        with DatabaseConnection(self.db_config) as db:
            for record in records:
                is_duplicate = self.check_duplicate(record)
                results.append(is_duplicate)
        
        return results
    
    def insert_record(self, record: ContractRecord) -> bool:
        """
        Insert a single record into database
        
        Args:
            record: ContractRecord to insert
            
        Returns:
            True if successful, False otherwise
        """
        record_dict = record.to_dict()
        
        # Filter out None values
        filtered_data = {k: v for k, v in record_dict.items() if v is not None}
        
        if not filtered_data:
            return False
        
        columns = ", ".join(filtered_data.keys())
        placeholders = ", ".join(["%s"] * len(filtered_data))
        values = tuple(filtered_data.values())
        
        with DatabaseConnection(self.db_config) as db:
            query = f"""
                INSERT INTO {self.table_name} ({columns})
                VALUES ({placeholders})
            """
            db.execute(query, values)
            db.commit()
        
        return True
    
    def insert_records_batch(self, records: List[ContractRecord]) -> int:
        """
        Insert multiple records into database
        
        Args:
            records: List of ContractRecord to insert
            
        Returns:
            Number of successfully inserted records
        """
        if not records:
            return 0
        
        inserted_count = 0
        
        with DatabaseConnection(self.db_config) as db:
            for record in records:
                try:
                    record_dict = record.to_dict()
                    filtered_data = {k: v for k, v in record_dict.items() if v is not None}
                    
                    if not filtered_data:
                        continue
                    
                    columns = ", ".join(filtered_data.keys())
                    placeholders = ", ".join(["%s"] * len(filtered_data))
                    values = tuple(filtered_data.values())
                    
                    query = f"""
                        INSERT INTO {self.table_name} ({columns})
                        VALUES ({placeholders})
                    """
                    db.execute(query, values)
                    inserted_count += 1
                except Exception as e:
                    print(f"Error inserting record: {e}")
                    continue
            
            db.commit()
        
        return inserted_count
    
    def get_all_records(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Retrieve all records from database
        
        Args:
            limit: Optional limit on number of records
            
        Returns:
            List of record dictionaries
        """
        with DatabaseConnection(self.db_config) as db:
            query = f"SELECT * FROM {self.table_name}"
            if limit:
                query += f" LIMIT {limit}"
            
            db.execute(query)
            return db.fetchall()
    
    def delete_all_records(self) -> int:
        """
        Delete all records from table (use with caution!)
        
        Returns:
            Number of deleted records
        """
        with DatabaseConnection(self.db_config) as db:
            db.execute(f"SELECT COUNT(*) as count FROM {self.table_name}")
            result = db.fetchone()
            count = result["count"] if result else 0
            
            db.execute(f"DELETE FROM {self.table_name}")
            db.commit()
            
            return count
