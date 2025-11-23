/**
 * Confirmation Dialog Component
 * Reusable confirmation modal for destructive actions
 */
interface ConfirmDialogProps {
    isOpen: boolean;
    title: string;
    message: string;
    confirmText?: string;
    cancelText?: string;
    onConfirm: () => void;
    onCancel: () => void;
    variant?: "danger" | "warning" | "info";
}

export default function ConfirmDialog({
    isOpen,
    title,
    message,
    confirmText = "Confirm",
    cancelText = "Cancel",
    onConfirm,
    onCancel,
    variant = "danger"
}: ConfirmDialogProps) {
    if (!isOpen) return null;

    const variantStyles = {
        danger: "bg-red-600 hover:bg-red-700",
        warning: "bg-yellow-600 hover:bg-yellow-700",
        info: "bg-primary hover:bg-primary/90"
    };

    return (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
            <div className="bg-white rounded-2xl p-6 max-w-md w-full mx-4 shadow-xl">
                <h3 className="text-lg font-semibold mb-2">{title}</h3>
                <p className="text-muted mb-6">{message}</p>
                <div className="flex gap-3">
                    <button
                        className="btn-secondary flex-1"
                        onClick={onCancel}
                    >
                        {cancelText}
                    </button>
                    <button
                        className={`flex-1 px-4 py-2 rounded-lg text-white font-medium transition-colors ${variantStyles[variant]}`}
                        onClick={onConfirm}
                    >
                        {confirmText}
                    </button>
                </div>
            </div>
        </div>
    );
}
