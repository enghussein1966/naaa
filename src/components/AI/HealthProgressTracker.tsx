// HealthDashboard.tsx
import React, { useMemo, useState, useEffect, useRef } from "react";
import { Link } from "react-router-dom";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  CardFooter,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ResponsiveContainer,
  Line,
  BarChart,
  Bar,
  Legend,
} from "recharts";
import {
  TrendingUp,
  TrendingDown,
  Minus,
  Target,
  Calendar,
  MessageCircle,
  Filter,
  Download,
  ChevronLeft,
  ChevronRight,
  BarChart2,
  RefreshCw,
  FileText,
} from "lucide-react";

/**
 * لوحة صحية متكاملة - Health Dashboard
 * -----------------------------------------------------------------------------
 * ملف واحد يحوي المكوّن الرئيسي والفرعيّات والبيانات الوهمية (mock data).
 * الهدف: لوحة عرض مؤشرات صحية تفاعلية، قابلة للتعديل والتمديد.
 *
 * ملاحظة: خصصت جميع النصوص باللغة العربية لسهولة الاستخدام للواجهات العربية.
 */

/* ============================
   Types / Interfaces
   ============================ */
interface HistoryPoint {
  date: string; // ISO date string
  value: number;
}

type Category = "vital" | "lab" | "lifestyle";

interface HealthMetric {
  id: string;
  name: string;
  currentValue: number;
  targetValue: number;
  unit: string;
  trend: "up" | "down" | "stable";
  changePercent: number;
  history: HistoryPoint[];
  category: Category;
}

/* ============================
   Helpers & Utilities
   ============================ */

// تنسيقات بسيطة للأرقام والتواريخ
const formatNumber = (n: number) => {
  if (Number.isInteger(n)) return n.toString();
  return n.toFixed(1);
};

const formatDateLabel = (isoDate: string) => {
  const d = new Date(isoDate);
  return d.toLocaleDateString("ar-IQ", { month: "short", day: "numeric" });
};

const formatFullDate = (isoDate: string) =>
  new Date(isoDate).toLocaleDateString("ar-IQ");

// حساب نسبة التقدم
const getProgressPercent = (current: number, target: number) =>
  Math.min((current / target) * 100, 100);

// مولّد بيانات وهمية لمجموعة زمنية
const generateHistory = (days: number, startValue: number, volatility = 4) => {
  const arr: HistoryPoint[] = [];
  const now = new Date();
  let value = startValue;
  for (let i = days - 1; i >= 0; i--) {
    const day = new Date(now);
    day.setDate(now.getDate() - i);
    // محاكاة تغير يومي بسيط
    const change = (Math.random() * volatility * 2 - volatility) * 0.5;
    value = Math.max(0, value + change);
    arr.push({ date: day.toISOString(), value: parseFloat(value.toFixed(2)) });
  }
  return arr;
};

// إنشاء معرف فريد بسيط
const uid = (prefix = "") =>
  prefix + Math.random().toString(36).slice(2, 9);

/* ============================
   Mock Data
   ============================ */

const MOCK_METRICS = (() => {
  // إنشاء بيانات لمجموعة مؤشرات شائعة
  const days = 90; // تاريخي لآخر 90 يوم
  const metrics: HealthMetric[] = [
    {
      id: "hr",
      name: "معدل ضربات القلب",
      currentValue: 72,
      targetValue: 70,
      unit: "نبضة/د",
      trend: "down",
      changePercent: -2,
      history: generateHistory(days, 75, 6),
      category: "vital",
    },
    {
      id: "bp_sys",
      name: "ضغط دم (النبضي)",
      currentValue: 122,
      targetValue: 120,
      unit: "mmHg",
      trend: "down",
      changePercent: -1.6,
      history: generateHistory(days, 125, 8),
      category: "vital",
    },
    {
      id: "bp_dia",
      name: "ضغط دم (الانبساطي)",
      currentValue: 78,
      targetValue: 80,
      unit: "mmHg",
      trend: "up",
      changePercent: 1.5,
      history: generateHistory(days, 76, 4),
      category: "vital",
    },
    {
      id: "glucose",
      name: "سكر صائم",
      currentValue: 95,
      targetValue: 90,
      unit: "mg/dL",
      trend: "down",
      changePercent: -1.0,
      history: generateHistory(days, 98, 6),
      category: "lab",
    },
    {
      id: "cholesterol",
      name: "كوليسترول كلي",
      currentValue: 180,
      targetValue: 170,
      unit: "mg/dL",
      trend: "down",
      changePercent: -0.5,
      history: generateHistory(days, 185, 8),
      category: "lab",
    },
    {
      id: "steps",
      name: "خطوات يومية (متوسط)",
      currentValue: 8500,
      targetValue: 10000,
      unit: "خطوة",
      trend: "stable",
      changePercent: 0,
      history: generateHistory(days, 8000, 3000),
      category: "lifestyle",
    },
    {
      id: "sleep",
      name: "مدة النوم (متوسط)",
      currentValue: 6.5,
      targetValue: 7,
      unit: "ساعة",
      trend: "up",
      changePercent: 3,
      history: generateHistory(days, 6.2, 0.8),
      category: "lifestyle",
    },
  ];
  // تحديث values الحالية من آخر نقطة في التاريخ لجعلها متسقة
  return metrics.map((m) => ({
    ...m,
    currentValue: m.history[m.history.length - 1].value,
  }));
})();

/* ============================
   Subcomponents
   ============================ */

/* ---------- Top Controls: TimeRange + Search + Export ---------- */
const TIME_RANGES = [
  { id: "7d", label: "آخر 7 أيام", days: 7 },
  { id: "30d", label: "آخر 30 يوم", days: 30 },
  { id: "90d", label: "آخر 90 يوم", days: 90 },
  { id: "1y", label: "آخر سنة", days: 365 },
];

function TopControls({
  timeRange,
  setTimeRange,
  onRefresh,
  onExport,
}: {
  timeRange: string;
  setTimeRange: (r: string) => void;
  onRefresh: () => void;
  onExport: () => void;
}) {
  return (
    <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-3">
      <div className="flex items-center gap-2">
        <Target className="h-5 w-5 text-medical-blue" />
        <h2 className="text-lg font-semibold">لوحة التتبع الصحي</h2>
        <Badge variant="outline" className="text-sm ml-2">
          {TIME_RANGES.find((t) => t.id === timeRange)?.label}
        </Badge>
      </div>

      <div className="flex items-center gap-2">
        <div className="flex items-center bg-white border rounded-md overflow-hidden">
          {TIME_RANGES.map((tr) => (
            <button
              key={tr.id}
              onClick={() => setTimeRange(tr.id)}
              className={`px-3 py-1 text-sm ${
                timeRange === tr.id
                  ? "bg-medical-blue text-white"
                  : "text-gray-700"
              }`}
            >
              {tr.label}
            </button>
          ))}
        </div>

        <Button variant="ghost" size="sm" onClick={onRefresh} title="تحديث البيانات">
          <RefreshCw className="h-4 w-4" />
        </Button>

        <div className="ml-2">
          <Button onClick={onExport} size="sm" variant="outline">
            <Download className="h-4 w-4 ml-2" />
            تصدير
          </Button>
        </div>
      </div>
    </div>
  );
}

/* ---------- Category Filter Tabs ---------- */
const CATEGORY_TABS = [
  { id: "all", label: "الكل" },
  { id: "vital", label: "العلامات الحيوية" },
  { id: "lab", label: "التحاليل" },
  { id: "lifestyle", label: "نمط الحياة" },
];

function CategoryTabs({
  active,
  setActive,
}: {
  active: string;
  setActive: (c: string) => void;
}) {
  return (
    <div className="flex gap-2">
      {CATEGORY_TABS.map((t) => (
        <button
          key={t.id}
          onClick={() => setActive(t.id)}
          className={`px-3 py-1 rounded-md text-sm ${
            active === t.id
              ? "bg-medical-blue text-white"
              : "bg-white border text-gray-700"
          }`}
        >
          {t.label}
        </button>
      ))}
    </div>
  );
}

/* ---------- MetricCard: عرض البطاقة لكل مؤشر ---------- */
function MetricCard({
  metric,
  onViewTrend,
  className,
}: {
  metric: HealthMetric;
  onViewTrend: (m: HealthMetric) => void;
  className?: string;
}) {
  const trendColor =
    metric.trend === "up" ? "text-green-600" : metric.trend === "down" ? "text-red-600" : "text-gray-600";

  const TrendIcon =
    metric.trend === "up" ? TrendingUp : metric.trend === "down" ? TrendingDown : Minus;

  return (
    <Card className={`border-l-4 border-l-blue-500 ${className || ""}`}>
      <CardContent className="p-4">
        <div className="flex justify-between items-start mb-2">
          <div>
            <h3 className="font-medium text-sm">{metric.name}</h3>
            <div className="text-xs text-gray-500">{metric.category}</div>
          </div>
          <Badge variant="outline" className="text-xs">
            {metric.unit}
          </Badge>
        </div>

        <div className="flex items-center justify-between mb-3">
          <div>
            <div className="text-2xl font-bold text-medical-blue">
              {formatNumber(metric.currentValue)}{" "}
              <span className="text-sm font-normal text-gray-500">{metric.unit}</span>
            </div>
            <div className="text-xs text-gray-500 mt-1">
              هدف: {metric.targetValue} {metric.unit}
            </div>
          </div>

          <div className="text-right">
            <TrendIcon className={`h-5 w-5 ${trendColor}`} />
            <div className={`text-sm font-medium ${trendColor}`}>
              {metric.changePercent > 0 ? "+" : ""}
              {metric.changePercent}%
            </div>
          </div>
        </div>

        <div>
          <div className="flex justify-between text-xs text-gray-500 mb-1">
            <span>التقدّم نحو الهدف</span>
            <span>
              {formatNumber(metric.currentValue)} / {metric.targetValue}
            </span>
          </div>
          <Progress value={getProgressPercent(metric.currentValue, metric.targetValue)} className="h-2" />
        </div>

        <div className="mt-3 flex items-center justify-between">
          <div className="text-xs text-gray-600">
            آخر تحديث: {formatFullDate(metric.history[metric.history.length - 1].date)}
          </div>
          <div className="flex items-center gap-2">
            <Button size="sm" variant="outline" onClick={() => onViewTrend(metric)}>
              <BarChart2 className="h-4 w-4 ml-2" />
              عرض التطور
            </Button>
            <Button size="sm" variant="ghost" asChild>
              <Link to={`/metrics/${metric.id}`}>تفاصيل</Link>
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

/* ---------- ChartPanel: مخطط تطوّر المؤشر ---------- */
function ChartPanel({ metric, days }: { metric: HealthMetric; days: number }) {
  // تصفية التاريخ حسب الأيام المطلوبة
  const slicedHistory = useMemo(() => {
    const cutoff = new Date();
    cutoff.setDate(cutoff.getDate() - (days - 1));
    return metric.history.filter((h) => new Date(h.date) >= cutoff);
  }, [metric.history, days]);

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center">
          <Calendar className="h-4 w-4 ml-2" />
          تطور {metric.name}
          <Badge variant="outline" className="text-xs mr-2">
            {metric.unit}
          </Badge>
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div style={{ width: "100%", height: 240 }}>
          <ResponsiveContainer>
            <AreaChart data={slicedHistory}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis
                dataKey="date"
                tickFormatter={formatDateLabel}
                minTickGap={20}
                fontSize={12}
              />
              <YAxis fontSize={12} />
              <Tooltip
                labelFormatter={(d) => formatFullDate(d as string)}
                formatter={(value: any) => [`${value}`, metric.unit]}
              />
              <Area type="monotone" dataKey="value" stroke="#3B82F6" fill="#93C5FD" fillOpacity={0.3} />
              <Line
                type="monotone"
                dataKey={() => metric.targetValue}
                stroke="#EF4444"
                strokeDasharray="5 5"
                dot={false}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </CardContent>
      <CardFooter className="text-xs text-gray-600">
        آخر قيمة: {formatNumber(metric.currentValue)} {metric.unit} — الهدف: {metric.targetValue} {metric.unit}
      </CardFooter>
    </Card>
  );
}

/* ---------- StatsSummary: إحصائيات سريعة لكل لوحة ---------- */
function StatsSummary({ metrics }: { metrics: HealthMetric[] }) {
  // حساب متوسط القيم وأعلى/أدنى من مجموعة المؤشرات
  const avgProgress = useMemo(() => {
    if (!metrics.length) return 0;
    const total = metrics.reduce((acc, m) => acc + getProgressPercent(m.currentValue, m.targetValue), 0);
    return total / metrics.length;
  }, [metrics]);

  const topImprovers = useMemo(() => {
    return [...metrics].sort((a, b) => b.changePercent - a.changePercent).slice(0, 3);
  }, [metrics]);

  const mostAtRisk = useMemo(() => {
    return [...metrics].sort((a, b) => getProgressPercent(a.currentValue, a.targetValue) - getProgressPercent(b.currentValue, b.targetValue)).slice(0, 3);
  }, [metrics]);

  return (
    <Card>
      <CardHeader>
        <CardTitle>ملخص سريع</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="p-3 bg-white rounded-md border">
            <div className="text-sm text-gray-500">متوسط التقدّم</div>
            <div className="text-2xl font-bold text-medical-blue">{formatNumber(avgProgress)}%</div>
            <Progress value={avgProgress} className="h-2 mt-2" />
          </div>

          <div className="p-3 bg-white rounded-md border">
            <div className="text-sm text-gray-500">تحسينات ملحوظة</div>
            <ul className="text-sm mt-2 space-y-1">
              {topImprovers.map((m) => (
                <li key={m.id} className="flex justify-between">
                  <span>{m.name}</span>
                  <span className="text-green-600">+{m.changePercent}%</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="p-3 bg-white rounded-md border">
            <div className="text-sm text-gray-500">مؤشرات بحاجة لعناية</div>
            <ul className="text-sm mt-2 space-y-1">
              {mostAtRisk.map((m) => (
                <li key={m.id} className="flex justify-between">
                  <span>{m.name}</span>
                  <span className="text-red-600">{formatNumber(getProgressPercent(m.currentValue, m.targetValue))}%</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

/* ---------- ExportTools: تصدير CSV / نصي ---------- */
function exportMetricsToCSV(metrics: HealthMetric[], filename = "health_metrics.csv") {
  const rows: string[] = [];
  // رأس الجدول
  rows.push(["id", "name", "currentValue", "targetValue", "unit", "trend", "changePercent", "category"].join(","));
  // كل مؤشر
  metrics.forEach((m) => {
    rows.push(
      [
        m.id,
        `"${m.name.replace(/"/g, '""')}"`,
        m.currentValue,
        m.targetValue,
        m.unit,
        m.trend,
        m.changePercent,
        m.category,
      ].join(",")
    );
  });

  // إنشاء blob وتنزيل
  const csv = rows.join("\n");
  const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

/* ============================
   Main Component: HealthDashboard
   ============================ */

export default function HealthDashboard() {
  // حالة البيانات: يمكن استبدالها ببيانات من API
  const [metrics, setMetrics] = useState<HealthMetric[]>(MOCK_METRICS);
  const [category, setCategory] = useState<string>("all");
  const [timeRange, setTimeRange] = useState<string>("90d");
  const [selectedMetric, setSelectedMetric] = useState<HealthMetric | null>(null);
  const [compactView, setCompactView] = useState<boolean>(false);
  const [search, setSearch] = useState<string>("");

  // مرجع للتنقل بين بطاقات (اختياري)
  const listRef = useRef<HTMLDivElement | null>(null);

  // حساب الأيام من التايم رينج
  const daysForRange = useMemo(() => {
    const t = TIME_RANGES.find((r) => r.id === timeRange);
    return t ? t.days : 90;
  }, [timeRange]);

  // فلترة مؤشرات بحسب الفئة ونص البحث
  const filteredMetrics = useMemo(() => {
    return metrics.filter((m) => {
      if (category !== "all" && m.category !== category) return false;
      if (search.trim()) {
        return m.name.toLowerCase().includes(search.trim().toLowerCase());
      }
      return true;
    });
  }, [metrics, category, search]);

  // تجديد بيانات وهمية (محاكاة refresh)
  const refreshData = () => {
    const newMetrics = metrics.map((m) => ({
      ...m,
      // تغيير طفيف في التاريخ (إضافة تقلب)
      history: m.history.map((h) => ({
        ...h,
        value: parseFloat((h.value * (1 + (Math.random() - 0.5) * 0.02)).toFixed(2)),
      })),
      currentValue: m.history[m.history.length - 1].value,
      changePercent: parseFloat(((Math.random() - 0.2) * 4).toFixed(1)),
    }));
    setMetrics(newMetrics);
  };

  // عرض/إخفاء تفصيل المقياس
  const handleViewTrend = (m: HealthMetric) => {
    setSelectedMetric(m);
    // تمرير إلى الأعلى في الشاشة إن لزم
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  // تنزيل CSV للمقاييس الحالية
  const handleExport = () => {
    exportMetricsToCSV(filteredMetrics, `health_metrics_${new Date().toISOString().slice(0,10)}.csv`);
  };

  // التنقل بين البطاقات (سابق/لاحق)
  const scrollCards = (dir: "left" | "right") => {
    if (!listRef.current) return;
    const el = listRef.current;
    const scrollAmount = el.clientWidth - 100;
    el.scrollBy({ left: dir === "left" ? -scrollAmount : scrollAmount, behavior: "smooth" });
  };

  // عند تغيير التايم رينج أو الفلتر ارجع الـ selectedMetric اذا لم ينطبق
  useEffect(() => {
    if (selectedMetric) {
      if (category !== "all" && selectedMetric.category !== category) {
        setSelectedMetric(null);
      } else if (!filteredMetrics.find((m) => m.id === selectedMetric.id)) {
        setSelectedMetric(null);
      }
    }
  }, [category, timeRange]);

  /* ============================
     Layout / Render
     ============================ */

  return (
    <div className="p-6 space-y-6">
      <TopControls
        timeRange={timeRange}
        setTimeRange={setTimeRange}
        onRefresh={refreshData}
        onExport={handleExport}
      />

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* عمود اليسار: ملخص وفلتر */}
        <div className="lg:col-span-1 space-y-4">
          <StatsSummary metrics={filteredMetrics} />

          <Card>
            <CardHeader>
              <CardTitle>فلتر ومعلومات</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div>
                  <div className="text-xs text-gray-500 mb-1">بحث</div>
                  <input
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                    placeholder="ابحث باسم المؤشر..."
                    className="w-full border rounded-md p-2 text-sm"
                  />
                </div>

                <div>
                  <div className="text-xs text-gray-500 mb-1">الفئة</div>
                  <CategoryTabs active={category} setActive={(c) => setCategory(c)} />
                </div>

                <div>
                  <div className="text-xs text-gray-500 mb-1">عرض</div>
                  <div className="flex gap-2">
                    <button
                      onClick={() => setCompactView(false)}
                      className={`px-3 py-1 rounded-md text-sm ${!compactView ? "bg-medical-blue text-white" : "bg-white border"}`}
                    >
                      موسع
                    </button>
                    <button
                      onClick={() => setCompactView(true)}
                      className={`px-3 py-1 rounded-md text-sm ${compactView ? "bg-medical-blue text-white" : "bg-white border"}`}
                    >
                      مدمج
                    </button>
                  </div>
                </div>

                <div className="flex gap-2">
                  <Button variant="outline" size="sm" onClick={() => scrollCards("left")}>
                    <ChevronLeft className="h-4 w-4" />
                    سابق
                  </Button>
                  <Button variant="outline" size="sm" onClick={() => scrollCards("right")}>
                    التالي
                    <ChevronRight className="h-4 w-4" />
                  </Button>
                </div>

                <div className="text-xs text-gray-500">
                  <strong>ملاحظة:</strong> البيانات هنا وهمية للأغراض العرضية. اربطها بواجهات API للحصول على بيانات حقيقية.
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>روابط سريعة</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex flex-col gap-2">
                <Link to="/ai-chat" className="text-sm text-medical-blue">• استشر الذكاء الاصطناعي</Link>
                <Link to="/reports" className="text-sm text-medical-blue">• تقارير ومشاركات</Link>
                <Link to="/settings" className="text-sm text-medical-blue">• إعدادات الحساب</Link>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* العمود الأوسط: بطاقات المؤشرات */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-md font-semibold">المؤشرات</h3>
            <div className="text-sm text-gray-500">
              عرض {filteredMetrics.length} مؤشرات — نطاق: {daysForRange} يوم
            </div>
          </div>

          {/* قائمة بطاقات قابلة للتمرير أفقياً */}
          <div ref={listRef} className="flex gap-4 overflow-x-auto pb-2">
            {filteredMetrics.map((m) => (
              <div key={m.id} className="min-w-[320px] flex-shrink-0">
                <MetricCard metric={m} onViewTrend={handleViewTrend} />
              </div>
            ))}
          </div>

          {/* اختيار مقياس مفصل */}
          <div>
            {selectedMetric ? (
              <>
                <div className="flex items-center justify-between mb-3">
                  <h4 className="text-lg font-semibold">تفصيل: {selectedMetric.name}</h4>
                  <div className="flex items-center gap-2">
                    <Button size="sm" variant="outline" onClick={() => setSelectedMetric(null)}>
                      إخفاء
                    </Button>
                    <Button size="sm" variant="default" onClick={() => exportMetricsToCSV([selectedMetric], `metric_${selectedMetric.id}.csv`)}>
                      <FileText className="h-4 w-4 ml-2" /> تصدير هذا المؤشر
                    </Button>
                  </div>
                </div>

                <ChartPanel metric={selectedMetric} days={daysForRange} />

                {/* مخططات مقارنة أو إضافية */}
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mt-4">
                  <Card>
                    <CardHeader>
                      <CardTitle>مقارنة القيم مع الهدف</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <ResponsiveContainer width="100%" height={200}>
                        <BarChart data={selectedMetric.history.slice(-daysForRange).map((h) => ({ date: h.date, value: h.value }))}>
                          <CartesianGrid strokeDasharray="3 3" />
                          <XAxis dataKey="date" tickFormatter={formatDateLabel} />
                          <YAxis />
                          <Tooltip labelFormatter={(d) => formatFullDate(d as string)} formatter={(v) => [`${v}`, selectedMetric.unit]} />
                          <Bar dataKey="value" name="القيمة" />
                          <Line type="monotone" dataKey={() => selectedMetric.targetValue} stroke="#EF4444" strokeDasharray="4 4" dot={false} />
                        </BarChart>
                      </ResponsiveContainer>
                    </CardContent>
                  </Card>

                  <Card>
                    <CardHeader>
                      <CardTitle>إحصائيات تاريخية</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="text-sm text-gray-700 space-y-2">
                        <div>أدنى قيمة: {Math.min(...selectedMetric.history.map((h) => h.value))} {selectedMetric.unit}</div>
                        <div>أعلى قيمة: {Math.max(...selectedMetric.history.map((h) => h.value))} {selectedMetric.unit}</div>
                        <div>المتوسط: {(selectedMetric.history.reduce((a, b) => a + b.value, 0) / selectedMetric.history.length).toFixed(2)} {selectedMetric.unit}</div>
                      </div>
                    </CardContent>
                  </Card>
                </div>
              </>
            ) : (
              <>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {/* رسمان للمقارنة السريعة لأولى اثنين من المؤشرات */}
                  {filteredMetrics.slice(0, 2).map((m) => (
                    <ChartPanel key={m.id} metric={m} days={daysForRange} />
                  ))}
                </div>
              </>
            )}
          </div>
        </div>
      </div>

      {/* تذييل: إظهار كل المؤشرات في جدول موجز */}
      <Card>
        <CardHeader>
          <CardTitle>قائمة المؤشرات</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full text-sm table-auto border-collapse">
              <thead>
                <tr className="text-xs text-gray-500">
                  <th className="p-2 text-right">المؤشر</th>
                  <th className="p-2">القيمة الحالية</th>
                  <th className="p-2">الهدف</th>
                  <th className="p-2">التقدم</th>
                  <th className="p-2">التغير</th>
                </tr>
              </thead>
              <tbody>
                {filteredMetrics.map((m) => (
                  <tr key={m.id} className="border-t">
                    <td className="p-2 text-right">{m.name}</td>
                    <td className="p-2">{formatNumber(m.currentValue)} {m.unit}</td>
                    <td className="p-2">{formatNumber(m.targetValue)} {m.unit}</td>
                    <td className="p-2">
                      <div className="w-40">
                        <Progress value={getProgressPercent(m.currentValue, m.targetValue)} className="h-2" />
                      </div>
                    </td>
                    <td className="p-2">{m.changePercent > 0 ? "+" : ""}{m.changePercent}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
        <CardFooter className="flex justify-between">
          <div className="text-xs text-gray-500">تم تحديث البيانات وهميًا ولا تمثل تشخيصًا طبيًا.</div>
          <div className="text-xs text-gray-500">عدد السجلات: {filteredMetrics.length}</div>
        </CardFooter>
      </Card>
    </div>
  );
}
