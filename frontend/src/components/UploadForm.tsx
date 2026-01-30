import { useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { InsuranceType, UploadStatus } from '../types'
import { uploadExcel } from '../services/api'
import './UploadForm.css'

const INSURANCE_OPTIONS = [
  { value: InsuranceType.TRAVEL, label: 'Travel Insurance' },
  { value: InsuranceType.VEHICLE, label: 'Vehicle Insurance' },
  { value: InsuranceType.MOTO, label: 'Motorcycle Insurance' },
  { value: InsuranceType.HEALTH, label: 'Health Insurance' },
  { value: InsuranceType.SOCIAL, label: 'Social Insurance' },
  { value: InsuranceType.MEDICAL, label: 'Medical Insurance' },
]

function UploadForm() {
  const [insuranceType, setInsuranceType] = useState<InsuranceType | ''>('')
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [status, setStatus] = useState<UploadStatus>(UploadStatus.IDLE)
  const [progress, setProgress] = useState(0)
  const [result, setResult] = useState<{
    type: 'success' | 'error'
    message: string
    details?: string
  } | null>(null)

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept: {
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
      'application/vnd.ms-excel': ['.xls'],
    },
    multiple: false,
    onDrop: (acceptedFiles) => {
      if (acceptedFiles.length > 0) {
        setSelectedFile(acceptedFiles[0])
        setResult(null)
      }
    },
  })

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!insuranceType) {
      alert('Please select insurance type')
      return
    }

    if (!selectedFile) {
      alert('Please select a file')
      return
    }

    setStatus(UploadStatus.UPLOADING)
    setProgress(0)
    setResult(null)

    try {
      const response = await uploadExcel(
        selectedFile,
        insuranceType as InsuranceType,
        setProgress
      )

      setStatus(UploadStatus.SUCCESS)
      setResult({
        type: 'success',
        message: '✅ Upload Successful!',
        details: `Records Processed: ${response.records_processed || 0}\nDuplicates Skipped: ${response.duplicates_found || 0}\nUpload ID: ${response.upload_id}`,
      })

      // Reset form
      setInsuranceType('')
      setSelectedFile(null)
    } catch (error: any) {
      setStatus(UploadStatus.ERROR)
      setResult({
        type: 'error',
        message: '❌ Upload Failed',
        details: error.response?.data?.message || error.message || 'Unknown error',
      })
    }
  }

  return (
    <form onSubmit={handleSubmit} className="upload-form">
      {/* Insurance Type Selector */}
      <div className="form-group">
        <label htmlFor="insuranceType">Insurance Type</label>
        <select
          id="insuranceType"
          value={insuranceType}
          onChange={(e) => setInsuranceType(e.target.value as InsuranceType)}
          required
          disabled={status === UploadStatus.UPLOADING}
        >
          <option value="">Select insurance type...</option>
          {INSURANCE_OPTIONS.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
      </div>

      {/* File Dropzone */}
      <div className="form-group">
        <label>Excel File</label>
        <div
          {...getRootProps()}
          className={`dropzone ${isDragActive ? 'drag-active' : ''} ${
            selectedFile ? 'has-file' : ''
          }`}
        >
          <input {...getInputProps()} />
          <div className="dropzone-icon">📁</div>
          <div className="dropzone-text">
            {selectedFile ? (
              <>
                <strong>{selectedFile.name}</strong>
                <br />
                <span className="file-size">
                  {(selectedFile.size / 1024).toFixed(1)} KB
                </span>
              </>
            ) : isDragActive ? (
              'Drop file here...'
            ) : (
              <>
                Drag & drop Excel file here
                <br />
                or click to browse
              </>
            )}
          </div>
        </div>
      </div>

      {/* Upload Button */}
      <button
        type="submit"
        className="upload-button"
        disabled={status === UploadStatus.UPLOADING}
      >
        {status === UploadStatus.UPLOADING
          ? `Uploading ${progress}%...`
          : 'Upload & Process'}
      </button>

      {/* Loading Spinner */}
      {status === UploadStatus.UPLOADING && (
        <div className="loading">
          <div className="spinner"></div>
          <p>Processing...</p>
        </div>
      )}

      {/* Result */}
      {result && (
        <div className={`result ${result.type}`}>
          <strong>{result.message}</strong>
          {result.details && (
            <pre className="result-details">{result.details}</pre>
          )}
        </div>
      )}
    </form>
  )
}

export default UploadForm
