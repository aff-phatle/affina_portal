"""
Travel insurance mapping configuration
Inherits from BaseInsuranceMapping
"""
from typing import Dict, List
from configs.mappings.base_mapping import BaseInsuranceMapping


class TravelMapping(BaseInsuranceMapping):
    """
    Travel Insurance (Du lịch) - Travel.xlsx
    
    Specific characteristics:
    - Has journey dates (startDateJourney, endDateJourney)
    - Has destination and scope (domestic/international)
    - Has payer information separate from insured person
    """
    
    def get_insurance_type(self) -> str:
        return "TRAVEL"
    
    def get_common_column_mapping(self) -> Dict[str, str]:
        """Override common mapping for Travel-specific Vietnamese headers"""
        return {
            'STT': 'row_number',
            'Ngày': 'upload_date',
            'Sản phẩm': 'majorName',
            'Số hợp đồng': 'contractId',
            'Đối tác nhà BH': 'companyProviderName',
            'Tên sale': 'saleId',
            'Channel': 'channelId',
            'Hình thức thanh toán': 'paymentMethod',
            'Phí bảo hiểm': 'feeInsurance',
        }
    
    def get_specific_column_mapping(self) -> Dict[str, str]:
        """Travel-specific Excel column mapping"""
        return {
            # Insured Person Info
            'Họ Và Tên': 'name',
            'Ngày sinh': 'dob',
            'CCCD/CMND/Pasport ID': 'license',
            
            # Journey Info
            'Ngày thanh toán': 'payment_date',
            'Ngày đi': 'startDateJourney',
            'Ngày về': 'endDateJourney',
            'Số ngày': 'journey_days',
            'Nơi đến': 'destination_text',
            'Phạm vi': 'domesticOrInternational_text',
            
            # Program Info
            'Gói tham gia': 'packageName',
            'Plan tham gia': 'programName',
            
            # Payer Info (người mua BH)
            'Họ tên người mua': 'payerName',
            'Ngày sinh.1': 'payerDob',
            'CCCD/CMND/Pasport ID người mua': 'payerLicense',
            'Số Điện thoại NMBH': 'payerPhone',
        }
    
    def get_specific_fields(self) -> List[str]:
        """Fields specific to travel insurance"""
        return [
            'name', 'dob', 'license',
            'startDateJourney', 'endDateJourney', 'journey_days',
            'destination_text', 'domesticOrInternational_text',
            'packageName',
            'payerName', 'payerDob', 'payerLicense', 'payerPhone',
            'payment_date', 'upload_date',
        ]
    
    def get_required_fields(self) -> List[str]:
        """Required fields for travel insurance validation"""
        return ['startDateJourney', 'endDateJourney', 'feeInsurance']
    
    def get_name_field(self) -> str:
        """Travel uses 'name' for insured person"""
        return 'name'
    
    @classmethod
    def get_file_keywords(cls) -> List[str]:
        return ["travel", "du lich", "dulich", "du_lich"]
