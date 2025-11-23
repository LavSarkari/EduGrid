/**
 * Toast Notification Component
 * Shows temporary success/error/info messages
 */
"use client";

import { useEffect, useState } from "react";

interface ToastProps {
    message: string;
    type?: "success" | "error" | "info" | "warning";
    duration?: number;
    onClose: () => void;
}

export default function Toast({ message, type = "info", duration = 3000, onClose }: ToastProps) {
    useEffect(() => {
        const timer = setTimeout(onClose, duration);
        return () => clearTimeout(timer);
    }, [duration, onClose]);

    const styles = {
        success: "bg-green-500 border-green-600",
        error: "bg-red-500 border-red-600",
        warning: "bg-yellow-500 border-yellow-600",
        info: "bg-blue-500 border-blue-600"
    };

    const icons = {
        success: "✓",
        error: "✗",
        warning: "⚠",
        info: "ℹ"
    };

    return (
        <div className={`fixed bottom-4 right-4 ${styles[type]} text-white px-6 py-3 rounded-lg shadow-lg border-l-4 flex items-center gap-3 animate-slide-up z-50`}>
            <span className="text-xl font-bold">{icons[type]}</span>
            <span className="font-medium">{message}</span>
            <button
                onClick={onClose}
                className="ml-4 text-white/80 hover:text-white text-xl leading-none"
            >
                ×
            </button>
        </div>
    );
}

// Hook for managing toasts
export function useToast() {
    const [toast, setToast] = useState<{ message: string; type: "success" | "error" | "info" | "warning" } | null>(null);

    const showToast = (message: string, type: "success" | "error" | "info" | "warning" = "info") => {
        setToast({ message, type });
    };

    const hideToast = () => setToast(null);

    return { toast, showToast, hideToast };
}
