/**
 * Loading Spinner Component
 * Reusable spinner for loading states
 */
export default function LoadingSpinner({ size = "md", message }: { size?: "sm" | "md" | "lg"; message?: string }) {
    const sizes = {
        sm: "h-4 w-4",
        md: "h-8 w-8",
        lg: "h-12 w-12"
    };

    return (
        <div className="flex flex-col items-center justify-center gap-3">
            <div className={`${sizes[size]} animate-spin rounded-full border-4 border-primary border-t-transparent`} />
            {message && <p className="text-sm text-muted">{message}</p>}
        </div>
    );
}
