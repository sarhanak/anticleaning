import React, { useState } from 'react';
import { ClassicDashboard } from './components/ClassicDashboard';
import { UploadZone } from './components/UploadZone';
import './index.css';

function App() {
    const [data, setData] = useState<any[]>([]);

    const handleUploadSuccess = (responseData: any, type: 'gst' | 'bank') => {
        // Transform response data to match Dashboard expected format if needed
        // Assuming responseData.preview_data matches BankRow interface roughly
        // We might need to map it.

        // For now, let's assume the backend returns 'preview_data' which is a list of rows
        if (responseData.preview_data) {
            const mappedData = responseData.preview_data.map((row: any) => ({
                date: row.date || '2023-01-01',
                narration: row.narration || '',
                amount: parseFloat(row.amount) || 0,
                suggested_ledger: row.suggested_ledger || 'Suspense A/c',
                status_color: row.risk_score === 'HIGH' ? 'red' : (row.confidence_score > 0.8 ? 'green' : 'yellow'), // Simple mapping
                confidence_score: row.confidence_score || 0.5,
                ledger_override: row.ledger_override,
                tds_section: row.tds_section,
                tds_amount: row.tds_amount
            }));
            setData(mappedData);
        }
    };

    if (data.length === 0) {
        return (
            <div className="min-h-screen bg-gray-100 flex items-center justify-center p-4">
                <div className="w-full max-w-4xl">
                    <h1 className="text-3xl font-bold text-center mb-8 text-gray-800">Molian Audit Platform</h1>
                    <UploadZone onScanComplete={handleUploadSuccess} />
                </div>
            </div>
        );
    }

    return (
        <ClassicDashboard
            data={data}
            onReset={() => setData([])}
        />
    );
}

export default App;
