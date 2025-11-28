'use client'

import { useState, useEffect } from 'react'
import { useSearchParams } from 'next/navigation'
import LoadingSpinner from '@/components/LoadingSpinner'
import Toast from '@/components/Toast'
import { timetablesAPI } from '@/lib/api'
import { GraduationCap, User, MapPin, AlertTriangle, BookOpen, Users, FlaskConical } from "lucide-react";

interface TimetableCell {
    day: string
    period: number
    subject_name: string
    faculty_name: string
    room_code: string
    is_lab: boolean
    batch_code?: string // Added for aggregated view
}

interface Timetable {
    id: number
    title: string
    batch_code?: string
    cells: TimetableCell[]
}

// Aggregated View Interface
interface AggregatedView {
    id: number | string
    name: string
    cells: TimetableCell[]
}

type ViewMode = 'batch' | 'teacher' | 'lab'

export default function MultiViewTimetablePage() {
    const searchParams = useSearchParams()
    const timetableId = searchParams.get('id')

    const [viewMode, setViewMode] = useState<ViewMode>('batch')
    const [loading, setLoading] = useState(false)

    // Raw data from API
    const [allTimetables, setAllTimetables] = useState<Timetable[]>([])

    // Processed data for each view
    const [batchViews, setBatchViews] = useState<AggregatedView[]>([])
    const [teacherViews, setTeacherViews] = useState<AggregatedView[]>([])
    const [labViews, setLabViews] = useState<AggregatedView[]>([])

    const [selectedEntityId, setSelectedEntityId] = useState<number | string>('')
    const [toast, setToast] = useState<{ message: string, type: 'success' | 'error' } | null>(null)

    const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
    const periods = [1, 2, 3, 4, 5, 6, 7, 8] // Extended to 8 periods

    useEffect(() => {
        loadData()
    }, [timetableId])

    const loadData = async () => {
        setLoading(true)
        try {
            let data: any[] = []

            if (timetableId) {
                // Load specific timetable
                const result = await timetablesAPI.getById(parseInt(timetableId))
                // Normalize structure: merge timetable info with cells
                if (result.timetable) {
                    data = [{ ...result.timetable, cells: result.cells }]
                }
            } else {
                // Load ALL approved timetables for Master View
                const result = await timetablesAPI.getAll({ status: 'APPROVED' })

                if (Array.isArray(result)) {
                    const detailPromises = result.map(t => timetablesAPI.getById(t.id))
                    const details = await Promise.all(detailPromises)
                    // Normalize structure
                    data = details.map(d => ({ ...d.timetable, cells: d.cells }))
                }
            }

            setAllTimetables(data)
            processData(data)

        } catch (error) {
            console.error('Error loading timetables:', error)
            setToast({ message: 'Failed to load data', type: 'error' })
        } finally {
            setLoading(false)
        }
    }

    const processData = (timetables: any[]) => {
        // 1. Batch View (Just list the timetables)
        const batches: AggregatedView[] = timetables.map(t => ({
            id: t.id,
            name: `${t.batch_code || t.batch?.code} - ${t.title || 'Timetable'}`,
            cells: t.cells || []
        }))
        setBatchViews(batches)

        // 2. Teacher View (Aggregate by faculty_name)
        const teacherMap = new Map<string, TimetableCell[]>()

        timetables.forEach(t => {
            t.cells?.forEach((cell: any) => {
                if (cell.faculty_name && cell.faculty_name !== 'N/A') {
                    const current = teacherMap.get(cell.faculty_name) || []
                    // Add batch info to cell for display
                    current.push({ ...cell, batch_code: t.batch_code || t.batch?.code })
                    teacherMap.set(cell.faculty_name, current)
                }
            })
        })

        const teachers: AggregatedView[] = Array.from(teacherMap.entries()).map(([name, cells]) => ({
            id: name, // Use name as ID for simplicity
            name: name,
            cells: cells
        })).sort((a, b) => a.name.localeCompare(b.name))

        setTeacherViews(teachers)

        // 3. Lab View (Aggregate by room_code where is_lab=true or room is known lab)
        const labMap = new Map<string, TimetableCell[]>()

        timetables.forEach(t => {
            t.cells?.forEach((cell: any) => {
                // Check if it's a lab session OR if the room is a lab (heuristic: usually room codes starting with L or LAB)
                // For now rely on is_lab flag or if room code contains "Lab"
                const isLab = cell.is_lab || (cell.room_code && cell.room_code.toLowerCase().includes('lab'))

                if (isLab && cell.room_code && cell.room_code !== 'N/A') {
                    const current = labMap.get(cell.room_code) || []
                    current.push({ ...cell, batch_code: t.batch_code || t.batch?.code })
                    labMap.set(cell.room_code, current)
                }
            })
        })

        const labs: AggregatedView[] = Array.from(labMap.entries()).map(([code, cells]) => ({
            id: code,
            name: code,
            cells: cells
        })).sort((a, b) => a.name.localeCompare(b.name))

        setLabViews(labs)

        // Set default selection
        if (timetableId && batches.length > 0) {
            setSelectedEntityId(batches[0].id)
        } else if (viewMode === 'batch' && batches.length > 0) {
            setSelectedEntityId(batches[0].id)
        }
    }

    // Handle view mode switch
    const handleViewModeChange = (mode: ViewMode) => {
        setViewMode(mode)
        setSelectedEntityId('') // Reset selection

        // Auto-select first item if available
        if (mode === 'batch' && batchViews.length > 0) setSelectedEntityId(batchViews[0].id)
        if (mode === 'teacher' && teacherViews.length > 0) setSelectedEntityId(teacherViews[0].id)
        if (mode === 'lab' && labViews.length > 0) setSelectedEntityId(labViews[0].id)
    }

    const getSelectedView = (): AggregatedView | undefined => {
        if (!selectedEntityId) return undefined

        if (viewMode === 'batch') return batchViews.find(v => v.id === selectedEntityId)
        if (viewMode === 'teacher') return teacherViews.find(v => v.id === selectedEntityId)
        if (viewMode === 'lab') return labViews.find(v => v.id === selectedEntityId)
        return undefined
    }

    const renderTimetableGrid = () => {
        const selectedView = getSelectedView()

        if (!selectedView) {
            return (
                <div className="text-center py-12 text-gray-500 bg-gray-50 rounded-lg border border-dashed border-gray-300">
                    <p className="text-lg font-medium">No entity selected</p>
                    <p className="text-sm mt-1">Please select a {viewMode === 'batch' ? 'Batch' : viewMode === 'teacher' ? 'Teacher' : 'Lab'} from the dropdown above.</p>
                </div>
            )
        }

        // Create a map of cells for easy lookup
        // Note: For aggregated views, we might have conflicts (multiple classes same time).
        // We should handle that by storing array of cells.
        const cellMap = new Map<string, TimetableCell[]>()

        selectedView.cells.forEach(cell => {
            const key = `${cell.day}-${cell.period}`
            const current = cellMap.get(key) || []
            current.push(cell)
            cellMap.set(key, current)
        })

        return (
            <div className="overflow-x-auto rounded-lg border border-gray-200 shadow-sm">
                <table className="w-full border-collapse bg-white text-sm">
                    <thead>
                        <tr className="bg-gray-50 text-gray-700">
                            <th className="border-b border-r border-gray-200 p-3 text-left font-semibold w-24 sticky left-0 bg-gray-50 z-10">Day / Period</th>
                            {periods.map(period => (
                                <th key={period} className="border-b border-r border-gray-200 p-3 text-center font-semibold min-w-[120px]">
                                    P{period}
                                </th>
                            ))}
                        </tr>
                    </thead>
                    <tbody>
                        {days.map(day => (
                            <tr key={day} className="hover:bg-gray-50 transition-colors">
                                <td className="border-b border-r border-gray-200 p-3 font-semibold text-gray-700 sticky left-0 bg-white z-10">
                                    {day}
                                </td>
                                {periods.map(period => {
                                    const cells = cellMap.get(`${day}-${period}`)

                                    return (
                                        <td
                                            key={period}
                                            className={`border-b border-r border-gray-200 p-2 align-top h-24 ${cells && cells.length > 1 ? 'bg-red-50' : ''
                                                }`}
                                        >
                                            {cells && cells.length > 0 ? (
                                                <div className="space-y-2">
                                                    {cells.map((cell, idx) => (
                                                        <div key={idx} className={`p-2 rounded border text-xs ${cell.is_lab ? 'bg-purple-50 border-purple-100' : 'bg-blue-50 border-blue-100'
                                                            }`}>
                                                            <div className="font-semibold text-gray-900">
                                                                {cell.subject_name || 'N/A'}
                                                            </div>

                                                            {/* Show Batch Code in Teacher/Lab View */}
                                                            {viewMode !== 'batch' && (
                                                                <div className="text-xs font-medium text-indigo-600 mt-0.5 flex items-center gap-1">
                                                                    <GraduationCap className="h-3 w-3" /> {cell.batch_code}
                                                                </div>
                                                            )}

                                                            {/* Show Faculty in Batch/Lab View */}
                                                            {viewMode !== 'teacher' && cell.faculty_name && (
                                                                <div className="text-gray-600 mt-0.5 flex items-center gap-1">
                                                                    <User className="h-3 w-3" /> {cell.faculty_name}
                                                                </div>
                                                            )}

                                                            {/* Show Room in Batch/Teacher View */}
                                                            {viewMode !== 'lab' && cell.room_code && (
                                                                <div className="text-gray-600 mt-0.5 flex items-center gap-1">
                                                                    <MapPin className="h-3 w-3" /> {cell.room_code}
                                                                </div>
                                                            )}

                                                            {cell.is_lab && (
                                                                <span className="inline-block mt-1 bg-purple-600 text-white text-[10px] px-1.5 py-0.5 rounded">
                                                                    LAB
                                                                </span>
                                                            )}
                                                        </div>
                                                    ))}
                                                    {cells.length > 1 && (
                                                        <div className="text-xs text-red-600 font-medium text-center flex items-center justify-center gap-1">
                                                            <AlertTriangle className="h-3 w-3" /> Conflict!
                                                        </div>
                                                    )}
                                                </div>
                                            ) : (
                                                <div className="text-gray-300 text-center text-xs py-4">—</div>
                                            )}
                                        </td>
                                    )
                                })}
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        )
    }

    return (
        <div className="space-y-6 pb-20">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div>
                    <h1 className="text-2xl font-bold text-gray-900">Master Schedule</h1>
                    <p className="text-gray-500 text-sm mt-1">
                        {timetableId
                            ? 'Viewing specific timetable details'
                            : 'Aggregated view of all approved timetables'}
                    </p>
                </div>
            </div>

            {/* View Mode Tabs */}
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
                <div className="border-b border-gray-200 bg-gray-50/50 p-1 flex gap-1">
                    <button
                        onClick={() => handleViewModeChange('batch')}
                        className={`flex-1 py-2.5 px-4 rounded-lg text-sm font-medium transition-all flex items-center justify-center gap-2 ${viewMode === 'batch'
                            ? 'bg-white text-primary shadow-sm ring-1 ring-gray-200'
                            : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
                            }`}
                    >
                        <BookOpen className="h-4 w-4" /> Batch View
                        <span className="ml-2 bg-gray-100 text-gray-600 px-2 py-0.5 rounded-full text-xs">
                            {batchViews.length}
                        </span>
                    </button>

                    <button
                        onClick={() => handleViewModeChange('teacher')}
                        className={`flex-1 py-2.5 px-4 rounded-lg text-sm font-medium transition-all flex items-center justify-center gap-2 ${viewMode === 'teacher'
                            ? 'bg-white text-primary shadow-sm ring-1 ring-gray-200'
                            : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
                            }`}
                    >
                        <Users className="h-4 w-4" /> Teacher View
                        <span className="ml-2 bg-gray-100 text-gray-600 px-2 py-0.5 rounded-full text-xs">
                            {teacherViews.length}
                        </span>
                    </button>

                    <button
                        onClick={() => handleViewModeChange('lab')}
                        className={`flex-1 py-2.5 px-4 rounded-lg text-sm font-medium transition-all flex items-center justify-center gap-2 ${viewMode === 'lab'
                            ? 'bg-white text-primary shadow-sm ring-1 ring-gray-200'
                            : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
                            }`}
                    >
                        <FlaskConical className="h-4 w-4" /> Lab View
                        <span className="ml-2 bg-gray-100 text-gray-600 px-2 py-0.5 rounded-full text-xs">
                            {labViews.length}
                        </span>
                    </button>
                </div>

                <div className="p-4 border-b border-gray-200 bg-white">
                    <div className="max-w-md">
                        <label className="block text-xs font-medium text-gray-700 mb-1.5 uppercase tracking-wide">
                            Select {viewMode === 'batch' ? 'Batch' : viewMode === 'teacher' ? 'Teacher' : 'Lab'}
                        </label>
                        <select
                            value={selectedEntityId}
                            onChange={(e) => setSelectedEntityId(e.target.value)}
                            className="w-full p-2.5 bg-gray-50 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-primary/20 focus:border-primary transition-all"
                        >
                            <option value="">-- Select --</option>
                            {viewMode === 'batch' && batchViews.map((v, idx) => (
                                <option key={`batch-${v.id}-${idx}`} value={v.id}>{v.name}</option>
                            ))}
                            {viewMode === 'teacher' && teacherViews.map((v, idx) => (
                                <option key={`teacher-${v.id}-${idx}`} value={v.id}>{v.name}</option>
                            ))}
                            {viewMode === 'lab' && labViews.map((v, idx) => (
                                <option key={`lab-${v.id}-${idx}`} value={v.id}>{v.name}</option>
                            ))}
                        </select>
                    </div>
                </div>

                <div className="p-6 bg-gray-50/30 min-h-[400px]">
                    {loading ? (
                        <div className="flex justify-center items-center h-64">
                            <LoadingSpinner size="lg" />
                        </div>
                    ) : (
                        renderTimetableGrid()
                    )}
                </div>
            </div>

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
