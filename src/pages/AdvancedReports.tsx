import React, { useState, useEffect, useMemo } from 'react';
import { toast } from 'sonner';
import {
  DollarSign,
  Users,
  CreditCard,
  Activity,
  BarChartHorizontal,
} from 'lucide-react';
import { DateRange } from 'react-day-picker';
import StatCard from '@/components/AdvancedReports/StatCard';
import ReportChart from '@/components/AdvancedReports/ReportChart';
import PieChartCard from '@/components/AdvancedReports/PieChartCard';
import { DateRangePicker } from '@/components/AdvancedReports/DateRangePicker';

const pieChartData = [
  { name: 'المجموعة أ', value: 400 },
  { name: 'المجموعة ب', value: 300 },
  { name: 'المجموعة ج', value: 300 },
  { name: 'المجموعة د', value: 200 },
];

const allData = [
  { name: '2023-01-15', sales: 4000, revenue: 5000, users: 150 },
  { name: '2023-02-10', sales: 3000, revenue: 4200, users: 120 },
  { name: '2023-03-05', sales: 2000, revenue: 3800, users: 100 },
  { name: '2023-04-20', sales: 2780, revenue: 4100, users: 130 },
  { name: '2023-05-18', sales: 1890, revenue: 3000, users: 90 },
  { name: '2023-06-23', sales: 2390, revenue: 3500, users: 110 },
  { name: '2023-07-30', sales: 3490, revenue: 4700, users: 140 },
];

const AdvancedReports: React.FC = () => {
  const [date, setDate] = useState<DateRange | undefined>({
    from: new Date(2023, 0, 1),
    to: new Date(2023, 6, 31),
  });
  const [chartData, setChartData] = useState(allData);
  const [quickRange, setQuickRange] = useState<'day' | 'week' | 'month' | 'year' | null>(null);
  const [filterKey, setFilterKey] = useState<'sales' | 'revenue' | 'users'>('sales');

  useEffect(() => {
    if (date?.from && date?.to) {
      const filteredData = allData.filter(item => {
        const itemDate = new Date(item.name);
        return itemDate >= date.from! && itemDate <= date.to!;
      });
      setChartData(filteredData);

      if (filteredData.length > 0) {
        toast.success('تم تحديث التقارير بنجاح!', {
          description: `عرض البيانات من ${date.from.toLocaleDateString()} إلى ${date.to.toLocaleDateString()}`,
        });
      } else {
        toast.error('لا توجد بيانات ضمن النطاق المحدد.');
      }
    }
  }, [date]);

  const stats = useMemo(() => {
    if (chartData.length === 0) return { total: 0, max: 0, min: 0, avg: 0, growth: 0 };
    const total = chartData.reduce((acc, item) => acc + item[filterKey], 0);
    const max = Math.max(...chartData.map(d => d[filterKey]));
    const min = Math.min(...chartData.map(d => d[filterKey]));
    const avg = total / chartData.length;

    const growth =
      chartData.length > 1
        ? ((chartData[chartData.length - 1][filterKey] - chartData[0][filterKey]) /
            chartData[0][filterKey]) *
          100
        : 0;
    return { total, max, min, avg, growth };
  }, [chartData, filterKey]);

  const handleQuickRange = (range: 'day' | 'week' | 'month' | 'year') => {
    const now = new Date();
    let from: Date;
    switch (range) {
      case 'day':
        from = new Date(now);
        break;
      case 'week':
        from = new Date(now);
        from.setDate(now.getDate() - 7);
        break;
      case 'month':
        from = new Date(now.getFullYear(), now.getMonth() - 1, now.getDate());
        break;
      case 'year':
        from = new Date(now.getFullYear() - 1, now.getMonth(), now.getDate());
        break;
    }
    setDate({ from, to: now });
    setQuickRange(range);
  };

  return (
    <div className="flex-1 space-y-6 p-8 pt-6">
      {/* رأس الصفحة ونطاق التاريخ */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between space-y-2 md:space-y-0">
        <h2 className="text-3xl font-bold tracking-tight">التقارير المتقدمة</h2>
        <div className="flex flex-col md:flex-row items-center space-y-2 md:space-y-0 md:space-x-2">
          <DateRangePicker date={date} setDate={setDate} />
          <div className="flex space-x-1 mt-2 md:mt-0">
            {['day', 'week', 'month', 'year'].map(r => (
              <button
                key={r}
                className={`px-3 py-1 rounded ${
                  quickRange === r ? 'bg-blue-600 text-white' : 'bg-gray-200'
                }`}
                onClick={() => handleQuickRange(r as any)}
              >
                {r === 'day' ? 'اليوم' : r === 'week' ? 'الأسبوع' : r === 'month' ? 'الشهر' : 'السنة'}
              </button>
            ))}
          </div>
          <select
            className="ml-2 p-1 border rounded"
            value={filterKey}
            onChange={e => setFilterKey(e.target.value as any)}
          >
            <option value="sales">المبيعات</option>
            <option value="revenue">الإيرادات</option>
            <option value="users">المستخدمون</option>
          </select>
        </div>
      </div>

      {/* إحصائيات */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-5">
        <StatCard
          title="إجمالي"
          value={stats.total.toLocaleString()}
          icon={<DollarSign className="h-4 w-4 text-muted-foreground" />}
          description={`تغير ${stats.growth.toFixed(2)}%`}
        />
        <StatCard
          title="أعلى قيمة"
          value={stats.max.toLocaleString()}
          icon={<BarChartHorizontal className="h-4 w-4 text-muted-foreground" />}
          description="الأداء الأعلى"
        />
        <StatCard
          title="أدنى قيمة"
          value={stats.min.toLocaleString()}
          icon={<CreditCard className="h-4 w-4 text-muted-foreground" />}
          description="الأداء الأدنى"
        />
        <StatCard
          title="متوسط الأداء"
          value={stats.avg.toFixed(2)}
          icon={<Activity className="h-4 w-4 text-muted-foreground" />}
          description="متوسط للفترة"
        />
        <StatCard
          title="عدد المستخدمين"
          value={chartData.reduce((acc, d) => acc + d.users, 0).toLocaleString()}
          icon={<Users className="h-4 w-4 text-muted-foreground" />}
          description="إجمالي المستخدمين"
        />
      </div>

      {/* الرسوم البيانية */}
      <div>
        {chartData.length > 0 ? (
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-7">
            <div className="col-span-4">
              <ReportChart
                title={`نظرة عامة على ${filterKey}`}
                data={chartData}
                xAxisKey="name"
                lineDataKeys={['sales', 'revenue', 'users']}
              />
            </div>
            <div className="col-span-3">
              <PieChartCard title="توزيع المستخدمين" data={pieChartData} />
            </div>
          </div>
        ) : (
          <div className="flex flex-col items-center justify-center h-96 border-2 border-dashed rounded-lg">
            <BarChartHorizontal className="h-16 w-16 text-gray-400" />
            <h3 className="text-xl font-semibold mt-4">لا توجد بيانات للعرض</h3>
            <p className="text-gray-500 mt-2">
              حاول تغيير النطاق الزمني أو تحقق مرة أخرى لاحقًا.
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default AdvancedReports;
