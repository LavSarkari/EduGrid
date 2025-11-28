/**
 * ConflictBadge Component
 * 
 * Displays conflict and warning badges with severity-based styling
 */

import React from 'react';
import { AlertTriangle, Zap, Info, Circle } from 'lucide-react';

interface ConflictBadgeProps {
    type: string;
    severity: 'CRITICAL' | 'WARNING' | 'INFO';
    message: string;
}

export default function ConflictBadge({ type, severity, message }: ConflictBadgeProps) {
    const getStyles = () => {
        switch (severity) {
            case 'CRITICAL':
                return 'bg-red-100 text-red-800 border-red-300';
            case 'WARNING':
                return 'bg-yellow-100 text-yellow-800 border-yellow-300';
            case 'INFO':
                return 'bg-blue-100 text-blue-800 border-blue-300';
            default:
                return 'bg-gray-100 text-gray-800 border-gray-300';
        }
    };

    const getIcon = () => {
        switch (severity) {
            case 'CRITICAL':
                return <AlertTriangle className="h-4 w-4" />;
            case 'WARNING':
                return <Zap className="h-4 w-4" />;
            case 'INFO':
                return <Info className="h-4 w-4" />;
            default:
                return <Circle className="h-2 w-2 mt-1" />;
        }
    };

    return (
        <div className={`flex items-start gap-2 p-2 rounded-md border text-xs ${getStyles()}`}>
            <span className="flex-shrink-0">{getIcon()}</span>
            <p className="flex-1">{message}</p>
        </div>
    );
}
