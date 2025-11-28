'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import LoadingSpinner from '@/components/LoadingSpinner'
import Toast from '@/components/Toast'
import { timetablesAPI, batchesAPI } from '@/lib/api'
import { CheckCircle, XCircle, Lightbulb, PartyPopper } from 'lucide-react';
import { API_BASE_URL } from '@/lib/constants';

interface Conflict {
  type: string
  severity: 'critical' | 'high' | 'medium' | 'low'
  message: string
  suggestions: string[]
  metadata?: Record<string, any>
}

interface ValidationReport {
  can_generate: boolean
  total_constraints: number
  violations: number
  violation_percentage: number
  conflicts: Conflict[]
}

export default function ConflictResolutionPage() {
  const router = useRouter()
  const [loading, setLoading] = useState(false)
  const [batches, setBatches] = useState<any[]>([])
  const [selectedBatch, setSelectedBatch] = useState<number | null>(null)
  const [semester, setSemester] = useState(2)
  const [report, setReport] = useState<ValidationReport | null>(null)
  const [toast, setToast] = useState<{ message: string, type: 'success' | 'error' } | null>(null)

  const [config, setConfig] = useState({
    working_days: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'],
    start_time: '09:00',
    end_time: '16:00',
    slot_duration: 60,
    break_duration: 60,
    fixed_breaks: [{ period: 5, label: 'Lunch' }],
  })

  useEffect(() => {
    loadBatches()
  }, [])

  const loadBatches = async () => {
    try {
      const data = await batchesAPI.getAll()
      setBatches(data)
      if (data.length > 0) {
        setSelectedBatch(data[0].id)
      }
    } catch (error) {
      console.error('Failed to load batches:', error)
      setToast({ message: 'Failed to load batches', type: 'error' })
    }
  }

  const checkConflicts = async () => {
    if (!selectedBatch) {
      setToast({ message: 'Please select a batch', type: 'error' })
      return
    }

    setLoading(true)
    try {
      const response = await fetch(`${API_BASE_URL}/timetables/check-conflicts/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        },
        credentials: 'include',
        body: JSON.stringify({
          batch_id: selectedBatch,
          semester,
          config
        })
      })

      if (!response.ok) {
        throw new Error('Failed to check conflicts')
      }

      const data = await response.json()
      setReport(data)

      if (data.can_generate) {
        setToast({ message: 'No critical conflicts found! Ready to generate.', type: 'success' })
      } else {
        setToast({ message: `Cannot generate: ${data.violation_percentage}% conflicts exceed 40% threshold`, type: 'error' })
      }
    } catch (error) {
      console.error('Error checking conflicts:', error)
      setToast({ message: 'Failed to check conflicts', type: 'error' })
    } finally {
      setLoading(false)
    }
  }

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'bg-red-50 border-red-300'
      case 'high': return 'bg-orange-50 border-orange-300'
      case 'medium': return 'bg-yellow-50 border-yellow-300'
      case 'low': return 'bg-blue-50 border-blue-300'
      default: return 'bg-gray-50 border-gray-300'
    }
  }

  const getSeverityBadge = (severity: string) => {
    switch (severity) {
      case 'critical': return 'bg-red-600 text-white'
      case 'high': return 'bg-orange-600 text-white'
      case 'medium': return 'bg-yellow-600 text-white'
      case 'low': return 'bg-blue-600 text-white'
      default: return 'bg-gray-600 text-white'
    }
  }

  const proceedWithGeneration = () => {
    router.push('/hod/create-timetable')
  }

  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-3xl font-bold mb-2">Pre-Generation Conflict Check</h1>
        <p className="text-gray-600">
          Validate timetable configuration before generation. System will prevent generation if conflicts exceed 40% threshold.
        </p>
      </div>

      {/* Configuration Form */}
      <div className="bg-white rounded-lg shadow p-6 mb-6">
        <h2 className="text-xl font-semibold mb-4">Generation Configuration</h2>

        <div className="grid grid-cols-2 gap-4 mb-4">
          <div>
            <label className="block text-sm font-medium mb-2">Batch</label>
            <select
              value={selectedBatch || ''}
              onChange={(e) => setSelectedBatch(Number(e.target.value))}
              className="w-full border rounded px-3 py-2"
            >
              {batches.map((batch) => (
                <option key={batch.id} value={batch.id}>
                  {batch.code} - {batch.program} Year {batch.year}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">Semester</label>
            <select
              value={semester}
              onChange={(e) => setSemester(Number(e.target.value))}
              className="w-full border rounded px-3 py-2"
            >
              {[1, 2, 3, 4, 5, 6, 7, 8].map((sem) => (
                <option key={sem} value={sem}>Semester {sem}</option>
              ))}
            </select>
          </div>
        </div>

        <div className="grid grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium mb-2">Start Time</label>
            <input
              type="time"
              value={config.start_time}
              onChange={(e) => setConfig({ ...config, start_time: e.target.value })}
              className="w-full border rounded px-3 py-2"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">End Time</label>
            <input
              type="time"
              value={config.end_time}
              onChange={(e) => setConfig({ ...config, end_time: e.target.value })}
              className="w-full border rounded px-3 py-2"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">Slot Duration (min)</label>
            <input
              type="number"
              value={config.slot_duration}
              onChange={(e) => setConfig({ ...config, slot_duration: Number(e.target.value) })}
              className="w-full border rounded px-3 py-2"
            />
          </div>
        </div>

        <button
          onClick={checkConflicts}
          disabled={loading}
          className="mt-6 bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700 disabled:bg-gray-300"
        >
          {loading ? 'Checking...' : 'Check for Conflicts'}
        </button>
      </div>

      {/* Validation Report */}
      {report && (
        <div className="space-y-6">
          {/* Summary Card */}
          <div className={`rounded-lg shadow p-6 ${report.can_generate ? 'bg-green-50 border-2 border-green-300' : 'bg-red-50 border-2 border-red-300'}`}>
            <h2 className="text-2xl font-bold mb-4 flex items-center gap-2">
              {report.can_generate ? <><CheckCircle className="h-8 w-8 text-green-600" /> Ready to Generate</> : <><XCircle className="h-8 w-8 text-red-600" /> Cannot Generate</>}
            </h2>

            <div className="grid grid-cols-3 gap-4 mb-4">
              <div className="bg-white p-4 rounded">
                <p className="text-sm text-gray-600">Total Constraints</p>
                <p className="text-3xl font-bold">{report.total_constraints}</p>
              </div>
              <div className="bg-white p-4 rounded">
                <p className="text-sm text-gray-600">Violations</p>
                <p className="text-3xl font-bold text-red-600">{report.violations}</p>
              </div>
              <div className="bg-white p-4 rounded">
                <p className="text-sm text-gray-600">Violation Rate</p>
                <p className="text-3xl font-bold">
                  <span className={report.violation_percentage > 40 ? 'text-red-600' : 'text-green-600'}>
                    {report.violation_percentage.toFixed(1)}%
                  </span>
                </p>
                <p className="text-xs text-gray-500 mt-1">Threshold: 40%</p>
              </div>
            </div>

            {report.can_generate && (
              <button
                onClick={proceedWithGeneration}
                className="bg-green-600 text-white px-6 py-3 rounded-lg hover:bg-green-700 font-semibold"
              >
                Proceed to Generate Timetable →
              </button>
            )}
          </div>

          {/* Conflicts List */}
          {report.conflicts.length > 0 && (
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-xl font-semibold mb-4">
                Detected Conflicts ({report.conflicts.length})
              </h3>

              <div className="space-y-4">
                {report.conflicts.map((conflict, index) => (
                  <div
                    key={index}
                    className={`border-2 rounded-lg p-4 ${getSeverityColor(conflict.severity)}`}
                  >
                    <div className="flex items-start justify-between mb-2">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-2">
                          <span className={`px-3 py-1 rounded text-xs font-semibold uppercase ${getSeverityBadge(conflict.severity)}`}>
                            {conflict.severity}
                          </span>
                          <span className="text-sm text-gray-600">{conflict.type}</span>
                        </div>
                        <p className="font-semibold text-lg">{conflict.message}</p>
                      </div>
                    </div>

                    {conflict.suggestions.length > 0 && (
                      <div className="mt-3 pt-3 border-t border-gray-300">
                        <p className="text-sm font-semibold mb-2 flex items-center gap-2"><Lightbulb className="h-4 w-4 text-yellow-500" /> Suggestions:</p>
                        <ul className="list-disc list-inside space-y-1">
                          {conflict.suggestions.map((suggestion, idx) => (
                            <li key={idx} className="text-sm">{suggestion}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {conflict.metadata && Object.keys(conflict.metadata).length > 0 && (
                      <div className="mt-3 pt-3 border-t border-gray-300">
                        <p className="text-xs font-semibold mb-1">Details:</p>
                        <div className="text-xs text-gray-700 space-y-1">
                          {Object.entries(conflict.metadata).map(([key, value]) => (
                            <div key={key}>
                              <span className="font-medium">{key}:</span>{' '}
                              {typeof value === 'object' ? JSON.stringify(value) : String(value)}
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          {report.conflicts.length === 0 && (
            <div className="bg-white rounded-lg shadow p-6 text-center">
              <div className="flex justify-center mb-4">
                <PartyPopper className="h-16 w-16 text-yellow-500" />
              </div>
              <h3 className="text-2xl font-bold mb-2">No Conflicts Detected!</h3>
              <p className="text-gray-600">All constraints are satisfied. You can proceed with generation.</p>
            </div>
          )}
        </div>
      )}

      {loading && (
        <div className="flex justify-center items-center py-12">
          <LoadingSpinner size="lg" />
        </div>
      )}

      {toast && (
        <Toast
          message={toast.message}
          type={toast.type}
          onClose={() => setToast(null)}
        />
      )}
    </div>
  )
}
