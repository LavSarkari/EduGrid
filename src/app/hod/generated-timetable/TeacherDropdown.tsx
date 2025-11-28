import React from 'react';

export interface DropdownOption {
    id: string;
    value: string;
    label: string;
    disabled?: boolean;
    group: 'Available' | 'Busy';
}

interface TeacherDropdownProps {
    options: DropdownOption[];
    selectedValue: string | null;
    onSelect: (value: string) => void;
    loading?: boolean;
}

export default function TeacherDropdown({
    options,
    selectedValue,
    onSelect,
    loading = false
}: TeacherDropdownProps) {
    if (loading) {
        return (
            <div className="w-full p-2 border border-gray-300 rounded-md bg-gray-50 text-sm text-gray-500">
                Loading options...
            </div>
        );
    }

    const availableOptions = options.filter(o => o.group === 'Available');
    const busyOptions = options.filter(o => o.group === 'Busy');

    return (
        <select
            value={selectedValue || ''}
            onChange={(e) => onSelect(e.target.value)}
            className="w-full p-2 border border-gray-300 rounded-md text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
        >
            <option value="">Select Subject (Teacher)...</option>

            {availableOptions.length > 0 && (
                <optgroup label="✅ Available">
                    {availableOptions.map((opt) => (
                        <option key={opt.id} value={opt.value}>
                            {opt.label}
                        </option>
                    ))}
                </optgroup>
            )}

            {busyOptions.length > 0 && (
                <optgroup label="❌ Busy / Conflict">
                    {busyOptions.map((opt) => (
                        <option key={opt.id} value={opt.value} disabled={opt.disabled}>
                            {opt.label}
                        </option>
                    ))}
                </optgroup>
            )}
        </select>
    );
}
