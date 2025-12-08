/**
 * EditableCell Component
 * 
 * Displays a timetable cell that can be clicked to edit
 * Shows dropdown for teacher selection with conflict detection
 */

import React, { useState, useEffect } from 'react';
import { Edit } from 'lucide-react';
import { timetableEditAPI, Teacher, Conflict } from '@/lib/api-edit';
import ConflictBadge from './ConflictBadge';
import TeacherDropdown, { DropdownOption } from './TeacherDropdown';

interface CellData {
    subject: string;
    room: string;
    faculty: string;
    is_break?: boolean;
    is_elective?: boolean;
    basket_id?: number;
}

interface EditableCellProps {
    timetableId: number;
    cellId: number;
    day: string;
    period: number;
    cell: CellData;
    isEditing: boolean;
    onEdit: () => void;
    onSave: (teacherId: number, subjectId?: number) => Promise<void>;
    onCancel: () => void;
}

export default function EditableCell({
    timetableId,
    cellId,
    day,
    period,
    cell,
    isEditing,
    onEdit,
    onSave,
    onCancel
}: EditableCellProps) {
    const [options, setOptions] = useState<DropdownOption[]>([]);
    const [selectedValue, setSelectedValue] = useState<string | null>(null);
    const [conflicts, setConflicts] = useState<Conflict[]>([]);
    const [warnings, setWarnings] = useState<Conflict[]>([]);
    const [loading, setLoading] = useState(false);
    const [validating, setValidating] = useState(false);
    const [saving, setSaving] = useState(false);

    const [error, setError] = useState<string | null>(null);

    // Load available teachers when editing starts
    useEffect(() => {
        if (isEditing) {
            loadAvailableTeachers();
        }
    }, [isEditing]);

    const loadAvailableTeachers = async () => {
        if (!timetableId) {
            setError("Invalid Timetable ID");
            return;
        }

        setLoading(true);
        setError(null);
        try {
            const data = await timetableEditAPI.getAvailableTeachers(
                timetableId,
                day,
                period
            );

            // Process teachers into options
            const newOptions: DropdownOption[] = [];

            // Available teachers
            if (data.available) {
                data.available.forEach(t => {
                    if (t.can_teach_subjects && t.can_teach_subjects.length > 0) {
                        t.can_teach_subjects.forEach(sub => {
                            newOptions.push({
                                id: `${t.id}-${sub.id}`,
                                value: `${t.id}-${sub.id}`,
                                label: `${sub.name} (${t.name})`,
                                group: 'Available'
                            });
                        });
                    } else {
                        // Fallback if no subjects known
                        newOptions.push({
                            id: `${t.id}-0`,
                            value: `${t.id}-0`,
                            label: `${t.name} (No Subject)`,
                            group: 'Available'
                        });
                    }
                });
            }

            // Busy teachers
            if (data.busy) {
                data.busy.forEach(t => {
                    newOptions.push({
                        id: `${t.id}-busy`,
                        value: `${t.id}-0`, // Dummy value
                        label: `${t.name} - ${t.reason}`,
                        disabled: true,
                        group: 'Busy'
                    });
                });
            }

            // Sort by Subject Name
            newOptions.sort((a, b) => a.label.localeCompare(b.label));

            setOptions(newOptions);
            if (newOptions.length === 0) {
                setError("No teachers found for this slot");
            }
        } catch (error: any) {
            console.error('Failed to load teachers:', error);
            setError(error.message || "Failed to load teachers");
        } finally {
            setLoading(false);
        }
    };

    const validateSelection = async (teacherId: number, subjectId?: number) => {
        setValidating(true);
        try {
            const validation = await timetableEditAPI.validateCellUpdate(
                timetableId,
                {
                    cell_id: cellId,
                    day,
                    period,
                    teacher_id: teacherId,
                    subject_id: subjectId
                }
            );
            setConflicts(validation.conflicts);
            setWarnings(validation.warnings);
        } catch (error) {
            console.error('Validation failed:', error);
        } finally {
            setValidating(false);
        }
    };

    const handleSelect = (value: string) => {
        setSelectedValue(value);
        const [tid, sid] = value.split('-').map(Number);
        if (tid) {
            validateSelection(tid, sid > 0 ? sid : undefined);
        }
    };

    const handleSave = async () => {
        if (!selectedValue) {
            alert('Please select a subject/teacher');
            return;
        }

        if (conflicts.length > 0) {
            alert('Cannot save: There are critical conflicts');
            return;
        }

        const [tid, sid] = selectedValue.split('-').map(Number);

        setSaving(true);
        try {
            await onSave(tid, sid > 0 ? sid : undefined);
            // Reset state
            setConflicts([]);
            setWarnings([]);
            setSelectedValue(null);
        } catch (error: any) {
            console.error('Save failed:', error);

            // Handle 409 Conflict
            if (error.response && error.response.status === 409 && error.response.data) {
                const data = error.response.data;
                if (data.conflicts) {
                    setConflicts(data.conflicts);
                    if (data.warnings) setWarnings(data.warnings);
                    return; // Don't show generic alert
                }
            }

            alert(error.message || 'Failed to save changes');
        } finally {
            setSaving(false);
        }
    };

    const handleCancel = () => {
        setConflicts([]);
        setWarnings([]);
        setSelectedValue(null);
        onCancel();
    };

    if (cell.is_break) {
        return (
            <div className="h-full flex items-center justify-center bg-yellow-50/50 -m-3 p-3">
                <span className="text-amber-600 font-medium text-xs uppercase tracking-wider">
                    Recess
                </span>
            </div>
        );
    }

    if (!isEditing) {
        // View mode - click to edit
        return (
            <div
                onClick={onEdit}
                className={`cursor-pointer -m-3 p-3 rounded transition-colors group relative ${cell.is_elective
                        ? 'bg-indigo-50 hover:bg-indigo-100 border-l-4 border-indigo-400'
                        : 'hover:bg-blue-50'
                    }`}
            >
                {cell.is_elective && (
                    <span className="absolute top-1 right-1 text-[10px] bg-indigo-200 text-indigo-800 px-1 rounded-sm font-bold">
                        E-{cell.basket_id}
                    </span>
                )}
                <div className="font-medium text-sm text-primary">{cell.subject}</div>
                <div className="text-xs text-muted">{cell.room}</div>
                <div className="text-xs text-muted">{cell.faculty}</div>
                <div className="text-xs text-blue-600 opacity-0 group-hover:opacity-100 transition-opacity mt-1 flex items-center gap-1">
                    <Edit className="h-3 w-3" /> Click to edit
                </div>
            </div>
        );
    }

    // Edit mode
    return (
        <div className="bg-blue-50 border-2 border-blue-500 rounded -m-3 p-3 space-y-2">
            <div className="text-xs font-medium text-gray-700 mb-1">
                Edit {day}-P{period}
            </div>

            {/* Teacher Selection */}
            <TeacherDropdown
                options={options}
                selectedValue={selectedValue}
                onSelect={handleSelect}
                loading={loading}
            />

            {/* Validation Status */}
            {validating && (
                <div className="text-xs text-gray-500 flex items-center gap-1">
                    <div className="animate-spin rounded-full h-3 w-3 border-2 border-blue-500 border-t-transparent"></div>
                    Validating...
                </div>
            )}

            {/* Conflicts */}
            {conflicts.length > 0 && (
                <div className="space-y-1">
                    {conflicts.map((conflict, idx) => (
                        <ConflictBadge
                            key={idx}
                            type={conflict.type}
                            severity={conflict.severity as any}
                            message={conflict.message}
                        />
                    ))}
                </div>
            )}

            {/* Warnings */}
            {warnings.length > 0 && (
                <div className="space-y-1">
                    {warnings.map((warning, idx) => (
                        <ConflictBadge
                            key={idx}
                            type={warning.type}
                            severity={warning.severity as any}
                            message={warning.message}
                        />
                    ))}
                </div>
            )}

            {/* Actions */}
            <div className="flex gap-2 pt-2">
                <button
                    onClick={handleSave}
                    disabled={!selectedValue || conflicts.length > 0 || saving || validating}
                    className="flex-1 bg-green-600 hover:bg-green-700 disabled:bg-gray-400 text-white text-xs py-1.5 px-3 rounded font-medium transition-colors"
                >
                    {saving ? 'Saving...' : validating ? 'Validating...' : 'Save'}
                </button>
                <button
                    onClick={handleCancel}
                    disabled={saving}
                    className="bg-gray-200 hover:bg-gray-300 text-gray-700 text-xs py-1.5 px-3 rounded font-medium transition-colors"
                >
                    Cancel
                </button>
            </div>
        </div>
    );
}
