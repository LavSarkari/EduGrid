/**
 * Progress Bar Component
 * Shows progress for multi-step operations
 */
interface ProgressBarProps {
    current: number;
    total: number;
    label?: string;
}

export default function ProgressBar({ current, total, label }: ProgressBarProps) {
    const percentage = Math.min(100, Math.round((current / total) * 100));

    return (
        <div className="w-full space-y-2">
            {label && (
                <div className="flex justify-between text-sm">
                    <span className="text-muted">{label}</span>
                    <span className="font-medium">{percentage}%</span>
                </div>
            )}
            <div className="h-2 w-full bg-gray-200 rounded-full overflow-hidden">
                <div
                    className="h-full bg-primary transition-all duration-300 ease-out"
                    style={{ width: `${percentage}%` }}
                />
            </div>
            <div className="flex justify-between text-xs text-muted">
                <span>Step {current} of {total}</span>
            </div>
        </div>
    );
}
