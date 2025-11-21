import React, { useState, useCallback } from 'react';
import { Upload, FileText, CreditCard } from 'lucide-react';
import { api } from '../services/api';

interface UploadZoneProps {
    onScanComplete: (data: any, type: 'gst' | 'bank') => void;
}

export const UploadZone: React.FC<UploadZoneProps> = ({ onScanComplete }) => {
    const [isDragging, setIsDragging] = useState(false);
    const [isScanning, setIsScanning] = useState(false);
    const [docType, setDocType] = useState<'gst' | 'bank'>('gst');

    const handleDrag = useCallback((e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === 'dragenter' || e.type === 'dragover') {
            setIsDragging(true);
        } else if (e.type === 'dragleave') {
            setIsDragging(false);
        }
    }, []);

    const handleDrop = useCallback(async (e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(false);

        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            await processFile(e.dataTransfer.files[0]);
        }
    }, [docType]);

    const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files[0]) {
            await processFile(e.target.files[0]);
        }
    };

    const processFile = async (file: File) => {
        setIsScanning(true);

        try {
            let data;
            if (docType === 'gst') {
                data = await api.scanFile(file);
            } else {
                data = await api.scanBankStatement(file);
            }
            onScanComplete(data, docType);
        } catch (error) {
            console.error("Scan Error:", error);
            alert("Scan failed. Please check the console for details.");
        } finally {
            setIsScanning(false);
        }
    };

    return (
        <div className="w-full max-w-2xl mx-auto p-6">
            {/* Document Type Toggle */}
            <div className="flex justify-center mb-8">
                <div className="bg-gray-100 p-1 rounded-lg inline-flex">
                    <button
                        onClick={() => setDocType('gst')}
                        className={`flex items-center px-4 py-2 rounded-md text-sm font-medium transition-all ${docType === 'gst'
                                ? 'bg-white text-blue-600 shadow-sm'
                                : 'text-gray-500 hover:text-gray-700'
                            }`}
                    >
                        <FileText size={18} className="mr-2" />
                        GST Invoices
                    </button>
                    <button
                        onClick={() => setDocType('bank')}
                        className={`flex items-center px-4 py-2 rounded-md text-sm font-medium transition-all ${docType === 'bank'
                                ? 'bg-white text-blue-600 shadow-sm'
                                : 'text-gray-500 hover:text-gray-700'
                            }`}
                    >
                        <CreditCard size={18} className="mr-2" />
                        Bank Statement
                    </button>
                </div>
            </div>

            <div
                className={`relative border-2 border-dashed rounded-xl p-12 transition-all duration-200 ease-in-out flex flex-col items-center justify-center text-center cursor-pointer
          ${isDragging ? 'border-blue-500 bg-blue-50' : 'border-gray-300 hover:border-gray-400 hover:bg-gray-50'}
          ${isScanning ? 'opacity-50 pointer-events-none' : ''}
        `}
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
                onClick={() => document.getElementById('file-upload')?.click()}
            >
                <input
                    id="file-upload"
                    type="file"
                    className="hidden"
                    accept=".xlsx,.xls,.csv"
                    onChange={handleFileSelect}
                />

                <div className="mb-4 p-4 bg-blue-100 rounded-full text-blue-600">
                    {isScanning ? (
                        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                    ) : (
                        docType === 'gst' ? <FileText size={32} /> : <CreditCard size={32} />
                    )}
                </div>

                <h3 className="text-xl font-semibold text-gray-900 mb-2">
                    {isScanning ? 'Scanning File...' : `Drag & Drop ${docType === 'gst' ? 'GST Invoices' : 'Bank Statement'}`}
                </h3>
                <p className="text-gray-500 text-sm max-w-sm">
                    {docType === 'gst'
                        ? 'Scans for Section 348 Risks & Tally Compatibility.'
                        : 'AI-powered categorization for Bank Reconciliation.'}
                </p>
            </div>
        </div>
    );
};
