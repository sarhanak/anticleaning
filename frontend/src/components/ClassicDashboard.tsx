import React, { useState } from 'react';
import {
    CheckCircle, AlertTriangle, AlertCircle, Download,
    ArrowLeft, FileText, ShieldCheck, ChevronRight
} from 'lucide-react';
import { api } from '../services/api';

// --- Mock Shadcn Components ---
const Badge = ({ children, variant = 'default' }: { children: React.ReactNode, variant?: 'default' | 'success' | 'warning' | 'destructive' }) => {
    const styles = {
        default: "bg-gray-100 text-gray-800",
        success: "bg-green-100 text-green-800",
        warning: "bg-yellow-100 text-yellow-800",
        destructive: "bg-red-100 text-red-800",
    };
    return (
        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${styles[variant]}`}>
            {children}
        </span>
    );
};

const Button = ({ children, onClick, variant = 'primary', className = '' }: any) => {
    const base = "inline-flex items-center justify-center px-4 py-2 border text-sm font-medium rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-offset-2";
    const styles = {
        primary: "border-transparent text-white bg-gray-900 hover:bg-gray-800 focus:ring-gray-500",
        outline: "border-gray-300 text-gray-700 bg-white hover:bg-gray-50 focus:ring-indigo-500",
        ghost: "border-transparent text-gray-500 hover:text-gray-700 hover:bg-gray-100"
    };
    // @ts-ignore
    return <button onClick={onClick} className={`${base} ${styles[variant]} ${className}`}>{children}</button>;
};

// --- Types ---
interface BankRow {
    date: string;
    narration: string;
    amount: number;
    suggested_ledger: string;
    status_color: 'green' | 'yellow' | 'red';
    confidence_score: number;
    ledger_override?: string;
    tds_section?: string;
    tds_amount?: number;
}

interface ClassicDashboardProps {
    data: BankRow[];
    onReset: () => void;
}

export const ClassicDashboard: React.FC<ClassicDashboardProps> = ({ data, onReset }) => {
    const [rows, setRows] = useState<BankRow[]>(data);
    const [selectedRow, setSelectedRow] = useState<number | null>(null);
    const [isExporting, setIsExporting] = useState(false);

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

    const handleTdsChange = (index: number, field: 'section' | 'amount', value: any) => {
        const newRows = [...rows];
        if (field === 'section') {
            newRows[index] = { ...newRows[index], tds_section: value };
        } else {
            newRows[index] = { ...newRows[index], tds_amount: parseFloat(value) || 0 };
        }
        setRows(newRows);
    };

    const handleExport = async () => {
        setIsExporting(true);
        try {
            // Call the new /generate-tally endpoint
            const blob = await api.generateTally(rows);

            // Create a link element, hide it, direct it towards the blob, and then 'click' it programmatically
            const url = window.URL.createObjectURL(new Blob([blob]));
            const link = document.createElement('a');
            link.href = url;
            link.setAttribute('download', 'Compliance_Packet.zip');
            document.body.appendChild(link);
            link.click();
            link.parentNode?.removeChild(link);

        } catch (error) {
            console.error("Export failed:", error);
            alert("Export failed.");
        } finally {
            setIsExporting(false);
        }
    };

    return (
        <div className="flex h-screen bg-gray-50 overflow-hidden">
            {/* Main Content */}
            <div className="flex-1 flex flex-col overflow-hidden">
                {/* Header */}
                <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
                    <div className="flex items-center">
                        <Button variant="ghost" onClick={onReset} className="mr-4">
                            <ArrowLeft size={18} />
                        </Button>
                        <div>
                            <h1 className="text-xl font-bold text-gray-900 flex items-center">
                                <ShieldCheck className="mr-2 text-gray-500" size={20} />
                                Audit Workspace
                            </h1>
                            <p className="text-xs text-gray-500 mt-1">Session ID: {Math.random().toString(36).substring(7).toUpperCase()}</p>
                        </div>
                    </div>
                    <div className="flex items-center space-x-3">
                        <div className="flex space-x-2 mr-4">
                            <Badge variant="success">{stats.green} Auto</Badge>
                            <Badge variant="warning">{stats.yellow} Review</Badge>
                            <Badge variant="destructive">{stats.red} Risk</Badge>
                        </div>
                        <Button onClick={handleExport} disabled={isExporting}>
                            {isExporting ? 'Signing...' : 'Approve & Sign'}
                        </Button>
                    </div>
                </header>

                {/* Table Area */}
                <main className="flex-1 overflow-auto p-6">
                    <div className="bg-white shadow-sm border border-gray-200 rounded-lg overflow-hidden">
                        <table className="min-w-full divide-y divide-gray-200">
                            <thead className="bg-gray-50">
                                <tr>
                                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Date</th>
                                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Narration</th>
                                    <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">Amount</th>
                                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Ledger</th>
                                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">TDS</th>
                                    <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">Action</th>
                                </tr>
                            </thead>
                            <tbody className="bg-white divide-y divide-gray-200">
                                {rows.map((row, index) => (
                                    <tr
                                        key={index}
                                        className={`hover:bg-gray-50 cursor-pointer transition-colors ${selectedRow === index ? 'bg-blue-50' : ''}`}
                                        onClick={() => setSelectedRow(index)}
                                    >
                                        <td className="px-6 py-4 whitespace-nowrap">
                                            {row.status_color === 'green' && <Badge variant="success">Match</Badge>}
                                            {row.status_color === 'yellow' && <Badge variant="warning">Review</Badge>}
                                            {row.status_color === 'red' && <Badge variant="destructive">Risk</Badge>}
                                        </td>
                                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{row.date}</td>
                                        <td className="px-6 py-4 text-sm text-gray-900 max-w-xs truncate" title={row.narration}>
                                            {row.narration}
                                        </td>
                                        <td className="px-6 py-4 whitespace-nowrap text-sm text-right font-medium text-gray-900">
                                            {row.amount.toFixed(2)}
                                        </td>
                                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                                            {row.suggested_ledger}
                                        </td>
                                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                                            {row.tds_section && row.tds_section !== 'NA' ? (
                                                <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-blue-100 text-blue-800">
                                                    {row.tds_section}
                                                </span>
                                            ) : '-'}
                                        </td>
                                        <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                                            <ChevronRight size={16} className="text-gray-400 inline-block" />
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </main>
            </div>

            {/* Side Panel (Review Mode) */}
            {selectedRow !== null && (
                <div className="w-96 bg-white border-l border-gray-200 shadow-xl flex flex-col h-full transform transition-transform duration-300 ease-in-out">
                    <div className="p-6 border-b border-gray-200 flex justify-between items-center">
                        <h2 className="text-lg font-medium text-gray-900">Transaction Details</h2>
                        <button onClick={() => setSelectedRow(null)} className="text-gray-400 hover:text-gray-500">
                            <span className="sr-only">Close</span>
                            <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                            </svg>
                        </button>
                    </div>

                    <div className="flex-1 overflow-y-auto p-6 space-y-6">
                        <div>
                            <label className="block text-sm font-medium text-gray-500">Narration</label>
                            <p className="mt-1 text-sm text-gray-900 bg-gray-50 p-3 rounded-md border border-gray-200">
                                {rows[selectedRow].narration}
                            </p>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-500">Ledger Classification</label>
                            <input
                                type="text"
                                value={rows[selectedRow].suggested_ledger}
                                onChange={(e) => handleLedgerChange(selectedRow, e.target.value)}
                                className="mt-1 block w-full border border-gray-300 rounded-md shadow-sm py-2 px-3 focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
                            />
                            <p className="mt-1 text-xs text-gray-500">
                                AI Confidence: {(rows[selectedRow].confidence_score * 100).toFixed(0)}%
                            </p>
                        </div>

                        <div className="border-t border-gray-200 pt-4">
                            <h3 className="text-sm font-medium text-gray-900 mb-3">TDS Compliance</h3>

                            <div className="grid grid-cols-2 gap-4">
                                <div>
                                    <label className="block text-xs font-medium text-gray-500">Section</label>
                                    <select
                                        value={rows[selectedRow].tds_section || 'NA'}
                                        onChange={(e) => handleTdsChange(selectedRow, 'section', e.target.value)}
                                        className="mt-1 block w-full border border-gray-300 rounded-md shadow-sm py-2 px-3 text-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                                    >
                                        <option value="NA">NA</option>
                                        <option value="194C">194C (Contractor)</option>
                                        <option value="194J">194J (Professional)</option>
                                        <option value="194I">194I (Rent)</option>
                                    </select>
                                </div>
                                <div>
                                    <label className="block text-xs font-medium text-gray-500">Amount</label>
                                    <input
                                        type="number"
                                        value={rows[selectedRow].tds_amount || 0}
                                        onChange={(e) => handleTdsChange(selectedRow, 'amount', e.target.value)}
                                        className="mt-1 block w-full border border-gray-300 rounded-md shadow-sm py-2 px-3 text-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                                    />
                                </div>
                            </div>
                        </div>
                    </div>

                    <div className="p-6 border-t border-gray-200 bg-gray-50">
                        <Button className="w-full" onClick={() => setSelectedRow(null)}>
                            Save Changes
                        </Button>
                    </div>
                </div>
            )}
        </div>
    );
};
