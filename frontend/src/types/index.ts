export enum InsuranceType {
  TRAVEL = 'TRAVEL',
  VEHICLE = 'VEHICLE',
  MOTO = 'MOTO',
  HEALTH = 'HEALTH',
  SOCIAL = 'SOCIAL',
  MEDICAL = 'MEDICAL',
}

export enum UploadStatus {
  IDLE = 'idle',
  UPLOADING = 'uploading',
  SUCCESS = 'success',
  ERROR = 'error',
}

export interface UploadResponse {
  upload_id: string
  status: string
  message: string
  records_processed?: number
  duplicates_found?: number
  errors?: string[]
  uploaded_at: string
}
