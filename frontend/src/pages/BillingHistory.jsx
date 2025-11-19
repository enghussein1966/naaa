import React, { useState, useEffect } from 'react';
import { getPayments } from '../services/subscription';
import LoadingSpinner from '../components/LoadingSpinner';
import DataTable from '../components/DataTable';
import './BillingHistory.css';

const BillingHistory = () => {
  const [payments, setPayments] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadPayments();
  }, []);

  const loadPayments = async () => {
    try {
      const data = await getPayments();
      setPayments(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const columns = [
    { field: 'id', label: 'رقم الفاتورة' },
    { field: 'amount', label: 'المبلغ' },
    { field: 'status', label: 'الحالة' },
    { field: 'paid_at', label: 'التاريخ' }
  ];

  const formattedPayments = payments.map(payment => ({
    ...payment,
    amount: `$${payment.amount}`,
    paid_at: payment.paid_at ? new Date(payment.paid_at).toLocaleDateString('ar') : '-'
  }));

  if (loading) return <LoadingSpinner />;

  return (
    <div className="billing-history-page">
      <h1>سجل الفواتير</h1>
      
      {payments.length === 0 ? (
        <div className="no-payments">
          <p>لا توجد فواتير بعد</p>
        </div>
      ) : (
        <>
          <DataTable
            columns={columns}
            data={formattedPayments}
            onRowClick={(payment) => {
              if (payment.receipt_url) {
                window.open(payment.receipt_url, '_blank');
              }
            }}
          />
          <div className="billing-note">
            انقر على أي فاتورة لعرض الإيصال
          </div>
        </>
      )}
    </div>
  );
};

export default BillingHistory;
