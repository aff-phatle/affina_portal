"""
Upload routes - handles HTTP endpoints for file upload
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import os
import shutil
from typing import Dict, Any

from services.excel_service import ExcelService
from services.duplicate_service import DuplicateService
from repositories.contract_repository import ContractRepository
from configs.database.db_config import db_config
from configs.app.settings import app_settings


router = APIRouter(prefix="/api/upload", tags=["upload"])


class UploadController:
    """Controller for upload operations"""
    
    def __init__(self):
        """Initialize controller with services"""
        self.excel_service = ExcelService()
        self.repository = ContractRepository(db_config)
        self.duplicate_service = DuplicateService(self.repository)
        
        # Ensure upload folder exists
        os.makedirs(app_settings.upload_folder, exist_ok=True)
    
    async def upload_excel(self, file: UploadFile) -> Dict[str, Any]:
        """
        Handle Excel file upload with duplicate checking
        
        Args:
            file: Uploaded Excel file
            
        Returns:
            Dictionary with upload results
        """
        try:
            # Validate file extension
            file_ext = os.path.splitext(file.filename)[1].lower()
            if file_ext not in app_settings.allowed_extensions:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid file type. Allowed: {', '.join(app_settings.allowed_extensions)}"
                )
            
            # Save uploaded file
            file_path = os.path.join(app_settings.upload_folder, file.filename)
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            # Detect insurance type
            try:
                insurance_type = self.excel_service.detect_insurance_type(file.filename)
            except ValueError as e:
                os.remove(file_path)
                raise HTTPException(status_code=400, detail=str(e))
            
            # Parse Excel file
            records, parse_errors = self.excel_service.process_excel_file(
                file_path, insurance_type
            )
            
            if parse_errors:
                return {
                    "success": False,
                    "message": "Validation errors found",
                    "errors": parse_errors,
                    "total_rows": len(records) + len(parse_errors),
                    "valid_rows": len(records),
                    "invalid_rows": len(parse_errors)
                }
            
            # Check for duplicates
            new_records, duplicate_records = self.duplicate_service.filter_duplicates(records)
            
            # Insert new records
            inserted_count = 0
            if new_records:
                inserted_count = self.repository.insert_records_batch(new_records)
            
            # Generate summary
            duplicate_summary = self.duplicate_service.get_duplicate_summary(
                total_count=len(records),
                new_count=len(new_records),
                duplicate_count=len(duplicate_records)
            )
            
            # Clean up uploaded file
            os.remove(file_path)
            
            return {
                "success": True,
                "message": f"Successfully processed {file.filename}",
                "filename": file.filename,
                "insurance_type": insurance_type,
                "total_records": len(records),
                "new_records": len(new_records),
                "duplicate_records": len(duplicate_records),
                "inserted_count": inserted_count,
                "duplicate_summary": duplicate_summary,
                "errors": []
            }
            
        except HTTPException:
            raise
        except Exception as e:
            # Clean up file if it exists
            if 'file_path' in locals() and os.path.exists(file_path):
                os.remove(file_path)
            
            raise HTTPException(
                status_code=500,
                detail=f"Error processing file: {str(e)}"
            )


# Initialize controller
upload_controller = UploadController()


@router.post("/excel")
async def upload_excel_file(file: UploadFile = File(...)):
    """
    Upload and process Excel file
    
    Args:
        file: Excel file to upload
        
    Returns:
        JSON response with processing results
    """
    result = await upload_controller.upload_excel(file)
    return JSONResponse(content=result)


@router.get("/status")
async def get_upload_status():
    """
    Get upload service status
    
    Returns:
        Status information
    """
    return {
        "status": "online",
        "service": "Excel Upload Service",
        "allowed_extensions": app_settings.allowed_extensions,
        "max_file_size_mb": app_settings.max_file_size / (1024 * 1024)
    }
