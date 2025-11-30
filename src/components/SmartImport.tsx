import { useState } from 'react';
import { timetablesAPI } from '@/lib/api';
import { Check, Upload, Save, FileSpreadsheet, Users, BookOpen, Building2, GraduationCap, AlertTriangle } from 'lucide-react';

interface SmartImportProps {
    onSuccess?: () => void;
}

export default function SmartImport({ onSuccess }: SmartImportProps) {
    const [step, setStep] = useState<'upload' | 'summary' | 'success'>('upload');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [report, setReport] = useState<any>(null);
    const [previewData, setPreviewData] = useState<any>(null);

    const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
        const selected = e.target.files?.[0];
        if (!selected) return;
        setLoading(true);
        setError('');

        try {
            const response = await timetablesAPI.importTimetable.preview(selected);
            setReport(response.report);
            setPreviewData(response.data);
            setStep('summary');
        } catch (err: any) {
            setError(err.message || 'Failed to analyze file');
        } finally {
            setLoading(false);
        }
    };

    const handleConfirm = async () => {
        setLoading(true);
        try {
            await timetablesAPI.importTimetable.confirm(
                previewData,
                {}, // No mappings needed for master data
                {}  // No enrichment needed
            );
            setStep('success');
            if (onSuccess) onSuccess();
        } catch (err: any) {
            setError(err.message || 'Import failed');
        } finally {
            setLoading(false);
        }
    };

    if (step === 'success') {
        return (
            <div className="text-center p-8 bg-green-50 rounded-lg">
                <div className="w-16 h-16 bg-green-100 text-green-600 rounded-full flex items-center justify-center mx-auto mb-4">
                    <Check className="w-8 h-8" />
                </div>
                <h3 className="text-xl font-bold text-green-800">Master Import Successful!</h3>
                <p className="text-green-600 mt-2">All faculty, subjects, rooms, and batches have been created.</p>
                <button onClick={() => setStep('upload')} className="mt-4 btn-primary">Import Another File</button>
            </div>
        );
    }

    return (
        <div className="space-y-6">
            {/* Step 1: Upload */}
            {step === 'upload' && (
                <div className="space-y-4">
                    <div className="border-2 border-dashed border-gray-300 rounded-xl p-8 text-center bg-gray-50 hover:bg-gray-100 transition-colors">
                        <input
                            type="file"
                            accept=".xlsx,.csv"
                            onChange={handleFileUpload}
                            className="hidden"
                            id="file-upload"
                        />
                        <label htmlFor="file-upload" className="cursor-pointer flex flex-col items-center">
                            <div className="w-12 h-12 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center mb-3">
                                <Upload className="w-6 h-6" />
                            </div>
                            <span className="text-lg font-medium text-gray-700">Upload Master Data File</span>
                            <span className="text-sm text-gray-500 mt-1">Supports .xlsx and .csv</span>
                        </label>
                        {loading && <p className="mt-4 text-sm text-blue-600 animate-pulse">Analyzing file...</p>}
                        {error && <p className="mt-4 text-sm text-red-600 bg-red-50 p-2 rounded">{error}</p>}
                    </div>

                    <div className="text-center">
                        <p className="text-sm text-gray-500 mb-2">Need the format?</p>
                        <button
                            onClick={() => timetablesAPI.importTimetable.downloadTemplate()}
                            className="text-blue-600 text-sm hover:underline flex items-center justify-center gap-1 mx-auto"
                        >
                            <FileSpreadsheet className="w-4 h-4" /> Download Master Data Template
                        </button>
                    </div>
                </div>
            )}

            {/* Step 2: Summary */}
            {step === 'summary' && report && (
                <div className="space-y-6">
                    <div className="bg-white border rounded-lg overflow-hidden">
                        <div className="p-4 bg-gray-50 border-b font-medium">Import Summary</div>
                        <div className="grid grid-cols-2 md:grid-cols-4 divide-x divide-gray-100">
                            <SummaryItem icon={Users} label="Faculty" count={report.summary.faculty} color="text-purple-600" bg="bg-purple-50" />
                            <SummaryItem icon={BookOpen} label="Subjects" count={report.summary.subjects} color="text-blue-600" bg="bg-blue-50" />
                            <SummaryItem icon={Building2} label="Rooms" count={report.summary.rooms} color="text-orange-600" bg="bg-orange-50" />
                            <SummaryItem icon={GraduationCap} label="Batches" count={report.summary.batches} color="text-green-600" bg="bg-green-50" />
                        </div>
                    </div>

                    {report.errors && report.errors.length > 0 && (
                        <div className="bg-red-50 p-4 rounded-lg border border-red-100">
                            <h4 className="flex items-center gap-2 font-semibold text-red-800 mb-2">
                                <AlertTriangle className="w-4 h-4" />
                                Issues Found
                            </h4>
                            <ul className="list-disc pl-5 text-sm text-red-700 space-y-1 max-h-40 overflow-y-auto">
                                {report.errors.map((err: string, i: number) => (
                                    <li key={i}>{err}</li>
                                ))}
                            </ul>
                        </div>
                    )}

                    <div className="flex justify-end gap-3 pt-4">
                        <button onClick={() => setStep('upload')} className="btn-secondary">Cancel</button>
                        <button
                            onClick={handleConfirm}
                            className="btn-primary flex items-center gap-2"
                            disabled={loading || (report.errors && report.errors.length > 0)}
                        >
                            {loading ? 'Importing...' : (
                                <>
                                    <Save className="w-4 h-4" />
                                    Confirm Import
                                </>
                            )}
                        </button>
                    </div>
                </div>
            )}
        </div>
    );
}

function SummaryItem({ icon: Icon, label, count, color, bg }: any) {
    return (
        <div className="p-4 flex flex-col items-center text-center gap-2">
            <div className={`w-10 h-10 rounded-full ${bg} ${color} flex items-center justify-center`}>
                <Icon className="w-5 h-5" />
            </div>
            <div>
                <div className="text-2xl font-bold text-gray-900">{count}</div>
                <div className="text-xs text-gray-500 uppercase tracking-wide">{label}</div>
            </div>
        </div>
    );
}
