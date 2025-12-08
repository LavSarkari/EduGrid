import { useState, useRef } from 'react';
import { importAPI } from '@/lib/api';

interface DataImportProps {
    type: 'faculty' | 'batches' | 'rooms' | 'subjects' | 'curriculum' | 'faculty_subjects';
    onSuccess?: () => void;
    onDataImported?: (data: any[]) => void;
}

export default function DataImport({ type, onSuccess, onDataImported }: DataImportProps) {
    const [file, setFile] = useState<File | null>(null);
    const [previewData, setPreviewData] = useState<any[]>([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string>('');
    const [successMsg, setSuccessMsg] = useState<string>('');
    const [importErrors, setImportErrors] = useState<string[]>([]);

    const fileInputRef = useRef<HTMLInputElement>(null);

    const handleDownloadTemplate = async () => {
        try {
            await importAPI.getTemplate(type);
        } catch (err: any) {
            setError(err.message || 'Failed to download template');
        }
    };

    const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
        const selectedFile = e.target.files?.[0];
        if (!selectedFile) return;

        setFile(selectedFile);
        setLoading(true);
        setError('');
        setSuccessMsg('');
        setImportErrors([]);

        try {
            const response = await importAPI.preview(type, selectedFile);
            setPreviewData(response.data);
        } catch (err: any) {
            setError(err.message || 'Failed to parse file');
            setFile(null);
        } finally {
            setLoading(false);
        }
    };

    const handleConfirm = async () => {
        if (!previewData.length) return;

        if (onDataImported) {
            onDataImported(previewData);
            setPreviewData([]);
            setFile(null);
            if (fileInputRef.current) fileInputRef.current.value = '';
            return;
        }

        setLoading(true);
        setError('');
        setImportErrors([]);

        try {
            const response = await importAPI.confirm(type, previewData);
            setSuccessMsg(response.message);
            if (response.errors && response.errors.length > 0) {
                setImportErrors(response.errors);
            } else {
                setPreviewData([]);
                setFile(null);
                if (fileInputRef.current) fileInputRef.current.value = '';
                if (onSuccess) onSuccess();
            }
        } catch (err: any) {
            setError(err.message || 'Import failed');
        } finally {
            setLoading(false);
        }
    };

    const handleCancel = () => {
        setFile(null);
        setPreviewData([]);
        setError('');
        setSuccessMsg('');
        setImportErrors([]);
        if (fileInputRef.current) fileInputRef.current.value = '';
    };

    return (
        <div className="space-y-4 p-4 border rounded-lg bg-gray-50">
            <div className="flex items-center justify-between">
                <h3 className="text-lg font-medium capitalize">Import {type}</h3>
                <button
                    onClick={handleDownloadTemplate}
                    className="text-sm text-primary hover:underline"
                >
                    Download Template
                </button>
            </div>

            {!previewData.length && !successMsg && (
                <div className="flex flex-col items-center justify-center p-8 border-2 border-dashed border-gray-300 rounded-lg bg-white">
                    <input
                        type="file"
                        accept=".csv, .xlsx"
                        onChange={handleFileChange}
                        className="hidden"
                        ref={fileInputRef}
                    />
                    <button
                        onClick={() => fileInputRef.current?.click()}
                        className="btn-primary"
                        disabled={loading}
                    >
                        {loading ? 'Uploading...' : 'Upload CSV/Excel'}
                    </button>
                    <p className="mt-2 text-xs text-muted">Supported formats: .csv, .xlsx</p>
                </div>
            )}

            {error && (
                <div className="p-3 bg-red-50 text-red-700 text-sm rounded-md">
                    {error}
                </div>
            )}

            {successMsg && (
                <div className="p-3 bg-green-50 text-green-700 text-sm rounded-md">
                    {successMsg}
                </div>
            )}

            {importErrors.length > 0 && (
                <div className="p-3 bg-yellow-50 text-yellow-800 text-sm rounded-md max-h-40 overflow-y-auto">
                    <p className="font-semibold">Some items were skipped due to errors:</p>
                    <ul className="list-disc pl-5 mt-1">
                        {importErrors.map((err, i) => (
                            <li key={i}>{err}</li>
                        ))}
                    </ul>
                </div>
            )}

            {previewData.length > 0 && (
                <div className="space-y-4">
                    <div className="flex items-center justify-between">
                        <p className="text-sm font-medium">Preview ({previewData.length} items)</p>
                        <div className="flex gap-2">
                            <button onClick={handleCancel} className="btn-secondary text-sm">Cancel</button>
                            <button onClick={handleConfirm} className="btn-primary text-sm" disabled={loading}>
                                {loading ? 'Importing...' : 'Confirm Import'}
                            </button>
                        </div>
                    </div>

                    <div className="overflow-x-auto max-h-60 border rounded bg-white">
                        <table className="w-full text-xs text-left">
                            <thead className="bg-gray-100 sticky top-0">
                                <tr>
                                    {Object.keys(previewData[0] || {}).map((key) => (
                                        <th key={key} className="p-2 border-b font-medium">{key}</th>
                                    ))}
                                </tr>
                            </thead>
                            <tbody>
                                {previewData.map((row, i) => (
                                    <tr key={i} className="border-b last:border-0 hover:bg-gray-50">
                                        {Object.values(row).map((val: any, j) => (
                                            <td key={j} className="p-2 truncate max-w-[200px]">{String(val)}</td>
                                        ))}
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>
            )}
        </div>
    );
}
