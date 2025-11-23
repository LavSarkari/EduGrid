'use client'

import { useState, useEffect } from 'react'
import { useSearchParams } from 'next/navigation'
import LoadingSpinner from '@/components/LoadingSpinner'
import Toast from '@/components/Toast'

interface TimetableCell {
    day: string
    period: number
    subject_name: string
    faculty_name: string
    room_code: string
    is_lab: boolean
}

interface Timetable {
    id: number
    title: string
    table_type: 'BATCH' | 'TEACHER' | 'LAB'
    table_ref_id: number
    entity_name: string
    cells: TimetableCell[]
}

type ViewMode = 'batch' | 'teacher' | 'lab'

export default function MultiViewTimetablePage() {
    const searchParams = useSearchParams()
    const timetableId = searchParams.get('id')

    const [viewMode, setViewMode] = useState<ViewMode>('batch')
    const [loading, setLoading] = useState(false)
    const [timetables, setTimetables] = useState<Record<ViewMode, Timetable[]>>({
        batch: [],
        teacher: [],
        lab: []
    })
    const [selectedTable, setSelectedTable] = useState<Timetable | null>(null)
    const [toast, setToast] = useState<{ message: string, type: 'success' | 'error' } | null>(null)

    const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
    const periods = [1, 2, 3, 4, 5, 6, 7]

    useEffect(() => {
        if (timetableId) {
            loadTimetables()
        }
    }, [timetableId])

    const loadTimetables = async () => {
        setLoading(true)
        try {
            // In a real implementation, this would fetch batch/teacher/lab views
            // For now, simulating the structure
            const response = await fetch(`http://localhost:8000/api/v1/timetables/${timetableId}/`, {
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('access_token')}`
                },
                credentials: 'include'
            })

            if (!response.ok) {
                throw new Error('Failed to load timetable')
            }

            const data = await response.json()

            // Group by table_type
            const grouped: Record<ViewMode, Timetable[]> = {
                batch: [],
                teacher: [],
                lab: []
            }

            // TODO: Replace with actual grouped data from API
            // For now, showing the main timetable as batch view
            grouped.batch = [data]

            setTimetables(grouped)
            if (grouped.batch.length > 0) {
                setSelectedTable(grouped.batch[0])
            }
        } catch (error) {
            console.error('Error loading timetables:', error)
            setToast({ message: 'Failed to load timetables', type: 'error' })
        } finally {
            setLoading(false)
        }
    }

    const handleViewModeChange = (mode: ViewMode) => {
        setViewMode(mode)
        const tablesForMode = timetables[mode]
        if (tablesForMode.length > 0) {
            setSelectedTable(tablesForMode[0])
        } else {
            setSelectedTable(null)
        }
    }

    const renderTimetableGrid = () => {
        if (!selectedTable) {
            return (
                <div className="text-center py-12 text-gray-500">
                    <p>No timetable data available for this view</p>
                    <p className="text-sm mt-2">Select a different view or entity</p>
                </div>
            )
        }

        // Create a map of cells for easy lookup
        const cellMap = new Map<string, TimetableCell>()
        selectedTable.cells?.forEach(cell => {
            const key = `${cell.day}-${cell.period}`
            cellMap.set(key, cell)
        })

        return (
            <div className="overflow-x-auto">
                <table className="w-full border-collapse bg-white">
                    <thead>
                        <tr className="bg-gradient-to-r from-blue-600 to-purple-600 text-white">
                            <th className="border border-gray-300 p-3 text-left font-semibold">Day / Period</th>
                            {periods.map(period => (
                                <th key={period} className="border border-gray-300 p-3 text-center font-semibold">
                                    Period {period}
                                </th>
                            ))}
                        </tr>
                    </thead>
                    <tbody>
                        {days.map(day => (
                            <tr key={day} className="hover:bg-gray-50">
                                <td className="border border-gray-300 p-3 font-semibold bg-gray-100">
                                    {day}
                                </td>
                                {periods.map(period => {
                                    const cell = cellMap.get(`${day}-${period}`)

                                    return (
                                        <td
                                            key={period}
                                            className={`border border-gray-300 p-2 text-sm ${cell?.is_lab ? 'bg-purple-50' : ''
                                                }`}
                                        >
                                            {cell ? (
                                                <div className="space-y-1">
                                                    <div className="font-semibold text-blue-700">
                                                        {cell.subject_name || 'N/A'}
                                                    </div>
                                                    {viewMode !== 'teacher' && cell.faculty_name && (
                                                        <div className="text-gray-600 text-xs">
                                                            👤 {cell.faculty_name}
                                                        </div>
                                                    )}
                                                    {viewMode !== 'lab' && cell.room_code && (
                                                        <div className="text-gray-600 text-xs">
                                                            🏫 {cell.room_code}
                                                        </div>
                                                    )}
                                                    {viewMode === 'teacher' && cell.room_code && (
                                                        <div className="text-gray-600 text-xs">
                                                            📍 {cell.room_code}
                                                        </div>
                                                    )}
                                                    {cell.is_lab && (
                                                        <span className="inline-block bg-purple-600 text-white text-xs px-2 py-0.5 rounded">
                                                            LAB
                                                        </span>
                                                    )}
                                                </div>
                                            ) : (
                                                <div className="text-gray-400 text-center">-</div>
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
        <div className="p-6">
            <div className="mb-6">
                <h1 className="text-3xl font-bold mb-2">Multi-View Timetable</h1>
                <p className="text-gray-600">
                    View timetables from different perspectives: Batch, Teacher, or Lab
                </p>
            </div>

            {/* View Mode Tabs */}
            <div className="bg-white rounded-lg shadow mb-6">
                <div className="border-b border-gray-200">
                    <nav className="flex space-x-2 p-2">
                        <button
                            onClick={() => handleViewModeChange('batch')}
                            className={`px-6 py-3 rounded-lg font-semibold transition-colors ${viewMode === 'batch'
                                    ? 'bg-blue-600 text-white'
                                    : 'text-gray-600 hover:bg-gray-100'
                                }`}
                        >
                            📚 Batch View
                            {timetables.batch.length > 0 && (
                                <span className="ml-2 bg-white text-blue-600 px-2 py-0.5 rounded-full text-xs">
                                    {timetables.batch.length}
                                </span>
                            )}
                        </button>

                        <button
                            onClick={() => handleViewModeChange('teacher')}
                            className={`px-6 py-3 rounded-lg font-semibold transition-colors ${viewMode === 'teacher'
                                    ? 'bg-green-600 text-white'
                                    : 'text-gray-600 hover:bg-gray-100'
                                }`}
                        >
                            👨‍🏫 Teacher View
                            {timetables.teacher.length > 0 && (
                                <span className="ml-2 bg-white text-green-600 px-2 py-0.5 rounded-full text-xs">
                                    {timetables.teacher.length}
                                </span>
                            )}
                        </button>

                        <button
                            onClick={() => handleViewModeChange('lab')}
                            className={`px-6 py-3 rounded-lg font-semibold transition-colors ${viewMode === 'lab'
                                    ? 'bg-purple-600 text-white'
                                    : 'text-gray-600 hover:bg-gray-100'
                                }`}
                        >
                            🔬 Lab View
                            {timetables.lab.length > 0 && (
                                <span className="ml-2 bg-white text-purple-600 px-2 py-0.5 rounded-full text-xs">
                                    {timetables.lab.length}
                                </span>
                            )}
                        </button>
                    </nav>
                </div>

                {/* Entity Selector */}
                {timetables[viewMode].length > 1 && (
                    <div className="p-4 border-b border-gray-200">
                        <label className="block text-sm font-medium mb-2">
                            Select {viewMode === 'batch' ? 'Batch' : viewMode === 'teacher' ? 'Teacher' : 'Lab'}:
                        </label>
                        <select
                            value={selectedTable?.id || ''}
                            onChange={(e) => {
                                const table = timetables[viewMode].find(t => t.id === Number(e.target.value))
                                setSelectedTable(table || null)
                            }}
                            className="w-full md:w-1/3 border rounded px-3 py-2"
                        >
                            {timetables[viewMode].map((table) => (
                                <option key={table.id} value={table.id}>
                                    {table.title || table.entity_name}
                                </option>
                            ))}
                        </select>
                    </div>
                )}

                {/* Timetable Grid */}
                <div className="p-6">
                    {loading ? (
                        <div className="flex justify-center py-12">
                            <LoadingSpinner size="large" />
                        </div>
                    ) : (
                        <div>
                            {selectedTable && (
                                <div className="mb-4">
                                    <h2 className="text-xl font-semibold">
                                        {selectedTable.title}
                                    </h2>
                                    <p className="text-sm text-gray-600">
                                        {viewMode === 'batch' && 'Student Perspective'}
                                        {viewMode === 'teacher' && 'Faculty Schedule'}
                                        {viewMode === 'lab' && 'Lab Room Utilization'}
                                    </p>
                                </div>
                            )}
                            {renderTimetableGrid()}
                        </div>
                    )}
                </div>
            </div>

            {/* Statistics Card */}
            {selectedTable && selectedTable.cells && (
                <div className="bg-white rounded-lg shadow p-6">
                    <h3 className="text-lg font-semibold mb-4">Statistics</h3>
                    <div className="grid grid-cols-4 gap-4">
                        <div className="bg-blue-50 p-4 rounded">
                            <p className="text-sm text-gray-600">Total Slots</p>
                            <p className="text-2xl font-bold">{days.length * periods.length}</p>
                        </div>
                        <div className="bg-green-50 p-4 rounded">
                            <p className="text-sm text-gray-600">Filled Slots</p>
                            <p className="text-2xl font-bold">{selectedTable.cells.length}</p>
                        </div>
                        <div className="bg-purple-50 p-4 rounded">
                            <p className="text-sm text-gray-600">Lab Sessions</p>
                            <p className="text-2xl font-bold">
                                {selectedTable.cells.filter(c => c.is_lab).length}
                            </p>
                        </div>
                        <div className="bg-orange-50 p-4 rounded">
                            <p className="text-sm text-gray-600">Utilization</p>
                            <p className="text-2xl font-bold">
                                {((selected Table.cells.length / (days.length * periods.length)) * 100).toFixed(0)}%
                            </p>
                        </div>
                    </div>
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
