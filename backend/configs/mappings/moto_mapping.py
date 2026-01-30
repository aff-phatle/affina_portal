"""
Moto insurance mapping configuration
Inherits from BaseInsuranceMapping
"""
from typing import Dict, List
from configs.mappings.base_mapping import BaseInsuranceMapping


class MotoMapping(BaseInsuranceMapping):
    """
    Moto Insurance (Xe máy) - Moto.xlsx
    
    Specific characteristics:
    - Has vehicle info (license plates, chassis, engine)
    - Has main benefit + side benefit fees
    - Uses uppercase Vietnamese headers
    """
    
    def get_insurance_type(self) -> str:
        return "MOTO"
    
    def get_common_column_mapping(self) -> Dict[str, str]:
        """Override common mapping for Moto-specific Vietnamese headers"""
        return {
            'Ngày update': 'modifiedAt',
            'STT': 'row_number',
            'Sản phẩm': 'majorName',
            'Số hợp đồng': 'contractId',
            'Đối tác nhà bảo hiểm': 'companyProviderName',
            'Code sale': 'saleId',
            'Chương trình': 'programName',
            'Channel': 'channelId',
            'Hình thức thanh toán': 'paymentMethod',
            'TỔNG PHÍ BẢO HIỂM': 'feeInsurance',
        }
    
    def get_specific_column_mapping(self) -> Dict[str, str]:
        """Moto-specific Excel column mapping"""
        return {
            # Vehicle Info
            'BIỂN SỐ XE': 'licensePlates',
            'SỐ KHUNG': 'chassisNumber',
            'SỐ MÁY': 'engineNumber',
            'LOẠI XE': 'type',
            'NHÃN HIỆU XE': 'maker',
            
            # Owner Info
            'TÊN KHÁCH HÀNG': 'name',
            'SỐ ĐIẸN THOẠI': 'phone',
            'Email': 'email',
            
            # Fee Info
            'PHÍ BẢO HIỂM TNDS BẮT BUỘC': 'feeMainBenefit',
            'PHÍ BẢO HIỂM TAI NẠN NNTX': 'feeSideBenefit',
            'SỐ NĂM': 'contractPeriodValue',
            
            # Contract Info
            'NGÀY CẤP ĐƠN': 'issue_date',
            'NGÀY BẮT ĐẦU': 'contractObjectStartDate',
            'NGÀY KẾT THÚC': 'contractObjectEndDate',
        }
    
    def get_specific_fields(self) -> List[str]:
        """Fields specific to moto insurance"""
        return [
            'name', 'phone', 'email',
            'licensePlates', 'chassisNumber', 'engineNumber',
            'type', 'maker',
            'feeMainBenefit', 'feeSideBenefit', 'contractPeriodValue',
            'contractObjectStartDate', 'contractObjectEndDate',
            'issue_date',
        ]
    
    def get_required_fields(self) -> List[str]:
        """Required fields for moto insurance validation"""
        return ['contractObjectStartDate', 'contractObjectEndDate', 'feeInsurance']
    
    def get_name_field(self) -> str:
        """Moto uses 'name' for owner"""
        return 'name'
    
    @classmethod
    def get_file_keywords(cls) -> List[str]:
        return ["moto", "xe may", "xemay", "xe_may"]
