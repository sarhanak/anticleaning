import React, { useState } from 'react';
import { CheckCircle, AlertTriangle, AlertCircle, Download, ArrowLeft } from 'lucide-react';

interface BankRow {
    date: string;
    narration: string;
    amount: number;
    suggested_ledger: string;
    status_color: 'green' | 'yellow' | 'red';
    confidence_score: number;
    ledger_override?: string; // For manual edits
}

interface BankDashboardProps {
    data: BankRow[];
    onReset: () => void;
}

export const BankDashboard: React.FC<BankDashboardProps> = ({ data, onReset }) => {
    const [rows, setRows] = useState<BankRow[]>(data);

    const stats = {
        green: rows.filter(r => r.status_color === 'green').length,
        yellow: rows.filter(r => r.status_color === 'yellow').length,
        red: rows.filter(r => r.status_color === 'red').length,
    };

    const handleLedgerChange = (index: number, newValue: string) => {
        const newRows = [...rows];
        newRows[index] = { ...newRows[index], suggested_ledger: newValue, ledger_override: newValue };
        setRows(newRows);
    };

    return (
        <div className="space-y-6">
            {/* Header */}
            <div className="flex items-center justify-between">
                <button
                    onClick={onReset}
                    className="flex items-center text-gray-600 hover:text-gray-900"
                >
                    <ArrowLeft size={20} className="mr-2" />
                    Back to Upload
                </button>
                <div className="flex space-x-3">
                    <button className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
                        <Download size={18} className="mr-2" />
                        Approve & Download Tally JSON
                    </button>
                </div>
            </div>

            {/* Stats Grid */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="bg-green-50 border border-green-200 p-4 rounded-xl flex items-center">
                    <div className="p-3 bg-green-100 rounded-full text-green-600 mr-4">
                        <CheckCircle size={24} />
                    </div>
                    <div>
                        <p className="text-sm text-green-600 font-medium">Auto-Categorized</p>
                        <p className="text-2xl font-bold text-green-700">{stats.green}</p>
                    </div>
                </div>

                <div className="bg-yellow-50 border border-yellow-200 p-4 rounded-xl flex items-center">
                    <div className="p-3 bg-yellow-100 rounded-full text-yellow-600 mr-4">
                        <AlertTriangle size={24} />
                    </div>
                    <div>
                        <p className="text-sm text-yellow-600 font-medium">Needs Review</p>
                        <p className="text-2xl font-bold text-yellow-700">{stats.yellow}</p>
                    </div>
                </div>

                <div className="bg-red-50 border border-red-200 p-4 rounded-xl flex items-center">
                    <div className="p-3 bg-red-100 rounded-full text-red-600 mr-4">
                        <AlertCircle size={24} />
                    </div>
                    <div>
                        <p className="text-sm text-red-600 font-medium">Suspense A/c</p>
                        <p className="text-2xl font-bold text-red-700">{stats.red}</p>
                    </div>
                </div>
            </div>

            {/* Smart Ledger Table */}
            <div className="bg-white border border-gray-200 rounded-xl overflow-hidden shadow-sm">
                <div className="px-6 py-4 border-b border-gray-200 bg-gray-50">
                    <h3 className="text-lg font-semibold text-gray-900">Smart Ledger Classification</h3>
                </div>
                <div className="overflow-x-auto">
                    <table className="w-full text-left text-sm text-gray-600">
                        <thead className="bg-gray-50 text-xs uppercase font-medium text-gray-500">
                            <tr>
                                <th className="px-6 py-3">Status</th>
                                <th className="px-6 py-3">Date</th>
                                <th className="px-6 py-3">Narration</th>
                                <th className="px-6 py-3 text-right">Amount</th>
                                <th className="px-6 py-3">Suggested Ledger</th>
                                <th className="px-6 py-3 text-right">Confidence</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-gray-200">
                            {rows.map((row, index) => (
                                <tr key={index} className="hover:bg-gray-50">
                                    <td className="px-6 py-4">
                                        <div className={`w-3 h-3 rounded-full ${row.status_color === 'green' ? 'bg-green-500' :
                                                row.status_color === 'yellow' ? 'bg-yellow-500' : 'bg-red-500'
                                            }`} />
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap">{row.date}</td>
                                    <td className="px-6 py-4 max-w-xs truncate" title={row.narration}>
                                        {row.narration}
                                    </td>
                                    <td className="px-6 py-4 text-right font-medium text-gray-900">
                                        {row.amount.toFixed(2)}
                                    </td>
                                    <td className="px-6 py-4">
                                        {row.status_color === 'green' ? (
                                            <span className="text-gray-900 font-medium">{row.suggested_ledger}</span>
                                        ) : (
                                            <input
                                                type="text"
                                                value={row.suggested_ledger}
                                                onChange={(e) => handleLedgerChange(index, e.target.value)}
                                                className="w-full border border-gray-300 rounded px-2 py-1 text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                                            />
                                        )}
                                    </td>
                                    <td className="px-6 py-4 text-right">
                                        {(row.confidence_score * 100).toFixed(0)}%
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
};
