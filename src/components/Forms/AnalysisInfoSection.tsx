import React, { useMemo, useState, useEffect } from 'react';
import { useForm, Controller } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import * as z from 'zod';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Popover, PopoverContent, PopoverTrigger } from '@/components/ui/popover';
import { IconSearch, IconPlus, IconTrash, IconSave } from '../icons';

// ==================================================
// Analysis database: extensive mapping of systems -> tests
// Each test object includes metadata used for validation, sample types, common units, and brief notes.
// This block is intentionally verbose and extensive to cover many clinical scenarios.
// ==================================================

const analysisBySystem: Record<
  string,
  {
    label: string;
    tests: {
      value: string;
      label: string;
      preferredSamples?: string[]; // allowed sample types
      note?: string;
      unit?: string;
      fast?: boolean; // indicates urgent-capable rapid test
    }[];
  }
> = {
  circulation: {
    label: 'جهاز الدوران / الدم',
    tests: [
      { value: 'cbc', label: 'تعداد الدم الكامل (CBC)', preferredSamples: ['venous', 'capillary'], unit: '', note: 'أساسي لتقييم الحالة العامة' },
      { value: 'rbc', label: 'عدد كريات الدم الحمراء', preferredSamples: ['venous'], unit: '10^12/L' },
      { value: 'wbc', label: 'عدد كريات الدم البيضاء', preferredSamples: ['venous'], unit: '10^9/L' },
      { value: 'platelets', label: 'عدد الصفائح الدموية', preferredSamples: ['venous'], unit: '10^9/L' },
      { value: 'esr', label: 'سرعة ترسيب الدم (ESR)', preferredSamples: ['venous'], unit: 'mm/hr', note: 'مؤشر التهاب غير محدد' },
      { value: 'coagulation', label: 'PT / INR (تخثر الدم)', preferredSamples: ['venous', 'plasma'], unit: '', note: 'هام قبل العمليات' },
    ],
  },
  liver: {
    label: 'الكبد / الجهاز الهضمي',
    tests: [
      { value: 'alt', label: 'ALT (إنزيم)', preferredSamples: ['serum'], unit: 'U/L' },
      { value: 'ast', label: 'AST (إنزيم)', preferredSamples: ['serum'], unit: 'U/L' },
      { value: 'bilirubin', label: 'البيليروبين (كلي/مباشر)', preferredSamples: ['serum'], unit: 'mg/dL' },
      { value: 'albumin', label: 'الألبومين', preferredSamples: ['serum'], unit: 'g/dL' },
      { value: 'alkphos', label: 'ALP (الفوسفاتاز القلوي)', preferredSamples: ['serum'], unit: 'U/L' },
      { value: 'ggi', label: 'GGT', preferredSamples: ['serum'], unit: 'U/L' },
    ],
  },
  kidney: {
    label: 'الكلى / الجهاز البولي',
    tests: [
      { value: 'urea', label: 'يوريا (BUN)', preferredSamples: ['serum'], unit: 'mg/dL' },
      { value: 'creatinine', label: 'كرياتينين', preferredSamples: ['serum'], unit: 'mg/dL' },
      { value: 'uric', label: 'حمض اليوريك', preferredSamples: ['serum'], unit: 'mg/dL' },
      { value: 'urinalysis', label: 'تحليل البول الكامل', preferredSamples: ['random', 'morning'], unit: '', note: 'يشمل مظهر، PH، بكتيريا، بروتين' },
      { value: 'electrolytes', label: 'Na / K / Cl', preferredSamples: ['serum'], unit: 'mmol/L' },
      { value: '24hour', label: 'بول 24 ساعة (بروتين/كرياتينين)', preferredSamples: ['24hour'], unit: '' },
    ],
  },
  endocrine: {
    label: 'الغدد الصماء / الهرمونات',
    tests: [
      { value: 'tsh', label: 'TSH', preferredSamples: ['serum'], unit: 'µIU/mL' },
      { value: 'free_t4', label: 'Free T4', preferredSamples: ['serum'], unit: 'ng/dL' },
      { value: 'free_t3', label: 'Free T3', preferredSamples: ['serum'], unit: 'pg/mL' },
      { value: 'insulin', label: 'أنسولين صائم', preferredSamples: ['serum'], unit: 'µIU/mL' },
      { value: 'cortisol', label: 'كورتيزول', preferredSamples: ['serum'], unit: 'µg/dL', note: 'أخذ توقيت العينة مهم' },
      { value: 'hba1c', label: 'HbA1c (سكر متوسط ٣ أشهر)', preferredSamples: ['venous'], unit: '%' },
    ],
  },
  metabolic: {
    label: 'التمثيل الغذائي / كيمياء حيوية',
    tests: [
      { value: 'glucose', label: 'سكر صائم / عشوائي', preferredSamples: ['serum'], unit: 'mg/dL', fast: true },
      { value: 'cholesterol', label: 'كوليسترول كلي', preferredSamples: ['serum'], unit: 'mg/dL' },
      { value: 'hdl', label: 'HDL', preferredSamples: ['serum'], unit: 'mg/dL' },
      { value: 'ldl', label: 'LDL', preferredSamples: ['serum'], unit: 'mg/dL' },
      { value: 'triglycerides', label: 'الدهون الثلاثية', preferredSamples: ['serum'], unit: 'mg/dL' },
      { value: 'electrolytes_bio', label: 'صوديوم/بوتاسيوم/كلورايد', preferredSamples: ['serum'], unit: 'mmol/L' },
    ],
  },
  infection: {
    label: 'الأمراض المعدية / مناعة',
    tests: [
      { value: 'crp', label: 'CRP', preferredSamples: ['serum'], unit: 'mg/L', fast: true },
      { value: 'hiv', label: 'HIV Ab/Ag', preferredSamples: ['serum'], unit: '' },
      { value: 'hepatitis', label: 'HEP A/B/C', preferredSamples: ['serum'], unit: '' },
      { value: 'covid_pcr', label: 'COVID-19 PCR', preferredSamples: ['swab'], unit: '', fast: true },
      { value: 'blood_culture', label: 'زراعة دم (Blood Culture)', preferredSamples: ['venous'], unit: '', note: 'خذ عينتين منفصلتين في أوقات مختلفة' },
    ],
  },
  respiratory: {
    label: 'الجهاز التنفسي',
    tests: [
      { value: 'sputum_culture', label: 'زرع بلغم', preferredSamples: ['sputum'], unit: '' },
      { value: 'tb_gene', label: 'فحص TB (PCR/GeneXpert)', preferredSamples: ['sputum'], unit: '', fast: false },
      { value: 'blood_gas', label: 'تحليل غازات الدم (ABG)', preferredSamples: ['arterial'], unit: '', note: 'عينة شريانية' },
    ],
  },
  others: {
    label: 'تحاليل أخرى ومتنوعة',
    tests: [
      { value: 'stool', label: 'تحليل براز (O/P)', preferredSamples: ['stool'], unit: '' },
      { value: 'biopsy', label: 'خزعة نسيج', preferredSamples: ['biopsy'], unit: '' },
      { value: 'allergy', label: 'اختبارات حساسية', preferredSamples: ['blood'], unit: '' },
    ],
  },
};

// ==================================================
// Validation schema with Zod
// ==================================================

const schema = z.object({
  system: z.string().min(1, 'اختر الجهاز أو العضو'),
  testType: z.string().min(1, 'اختر نوع التحليل'),
  sampleDate: z.string().min(1, 'ادخل تاريخ أخذ العينة'),
  receivedDate: z.string().optional(),
  sampleType: z.string().min(1, 'حدد نوع العينة'),
  urgencyLevel: z.enum(['critical', 'urgent', 'normal']).optional(),
  labTechnician: z.string().min(1, 'ادخل اسم فني المختبر'),
  notes: z.string().optional(),
  additionalTests: z.array(z.object({ value: z.string(), label: z.string() })).optional(),
});

type FormSchema = z.infer<typeof schema>;

// ==================================================
// Utilities: fuzzy search (simple, pure, no deps)
// ==================================================

function fuzzyMatchScore(query: string, target: string): number {
  // simple score: number of sequential matched characters (case-insensitive)
  query = query.toLowerCase();
  target = target.toLowerCase();
  if (!query) return 0;
  let qi = 0;
  let score = 0;
  for (let ti = 0; ti < target.length && qi < query.length; ti++) {
    if (target[ti] === query[qi]) {
      score += 2; // reward sequential match
      qi += 1;
    }
  }
  // short bonus for exact substring
  if (target.indexOf(query) !== -1) score += 3;
  return score;
}

function buildTestsList() {
  const all: { value: string; label: string; system: string }[] = [];
  for (const [sys, meta] of Object.entries(analysisBySystem)) {
    for (const t of meta.tests) all.push({ value: t.value, label: t.label, system: sys });
  }
  return all;
}

const ALL_TESTS = buildTestsList();

// ==================================================
// Main component (big and feature-rich)
// ==================================================

export default function AnalysisInfoSectionAdvanced({
  initialData,
  onSave,
}: {
  initialData?: Partial<FormSchema>;
  onSave?: (payload: FormSchema) => void;
}) {
  const {
    control,
    handleSubmit,
    watch,
    setValue,
    formState: { errors, isDirty },
  } = useForm<FormSchema>({
    resolver: zodResolver(schema),
    defaultValues: {
      system: initialData?.system || '',
      testType: initialData?.testType || '',
      sampleDate: initialData?.sampleDate || '',
      receivedDate: initialData?.receivedDate || '',
      sampleType: initialData?.sampleType || '',
      urgencyLevel: initialData?.urgencyLevel || 'normal',
      labTechnician: initialData?.labTechnician || '',
      notes: initialData?.notes || '',
      additionalTests: initialData?.additionalTests || [],
    },
  });

  const watchedSystem = watch('system');
  const watchedTest = watch('testType');
  const watchedUrgency = watch('urgencyLevel');
  const watchedAdditional = watch('additionalTests');

  const [query, setQuery] = useState('');
  const [searchResults, setSearchResults] = useState<typeof ALL_TESTS>([]);

  useEffect(() => {
    // simple fuzzy search over ALL_TESTS
    if (!query) return setSearchResults([]);
    const scored = ALL_TESTS.map((t) => ({
      t,
      score: fuzzyMatchScore(query, t.label) + fuzzyMatchScore(query, t.value),
    }))
      .filter((s) => s.score > 0)
      .sort((a, b) => b.score - a.score)
      .slice(0, 50)
      .map((s) => s.t);
    setSearchResults(scored);
  }, [query]);

  const systemTests = useMemo(() => {
    return watchedSystem ? analysisBySystem[watchedSystem]?.tests || [] : [];
  }, [watchedSystem]);

  function addAdditional(test: { value: string; label: string }) {
    const arr = watchedAdditional || [];
    if (!arr.find((x) => x.value === test.value)) {
      setValue('additionalTests', [...arr, test as any]);
    }
  }

  function removeAdditional(value: string) {
    setValue('additionalTests', (watchedAdditional || []).filter((t) => t.value !== value));
  }

  function onSubmit(data: FormSchema) {
    // final normalization: ensure primary test is included in additionalTests preview
    if (data.testType) {
      const primary = ALL_TESTS.find((t) => t.value === data.testType);
      if (primary) {
        const already = data.additionalTests || [];
        if (!already.find((x) => x.value === primary.value)) {
          data.additionalTests = [...already, { value: primary.value, label: primary.label }];
        }
      }
    }
    if (onSave) onSave(data);
    // naive local feedback
    console.log('Saved payload:', data);
    alert('تم حفظ بيانات العينة (راجع الكونسول للمخرجات)');
  }

  // dynamic color by urgency
  const priorityColor = {
    critical: 'border-red-600 bg-red-50 dark:bg-red-900/20',
    urgent: 'border-amber-500 bg-amber-50 dark:bg-amber-900/20',
    normal: 'border-slate-200 bg-white dark:bg-slate-900',
  }[watchedUrgency || 'normal'];

  return (
    <form onSubmit={handleSubmit(onSubmit)} className={`rounded-2xl p-6 border ${priorityColor} space-y-6`}>
      <div className="flex items-center gap-3">
        <svg className="h-6 w-6 text-green-700" viewBox="0 0 24 24" fill="none">
          <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2" />
        </svg>
        <h2 className="text-lg font-semibold">معلومات التحليل — دقة متقدمة</h2>
        <div className="ml-auto text-sm text-slate-500">نسخة متقدمة وموسعة</div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div>
          <Label>الجهاز/العضو</Label>
          <Controller
            control={control}
            name="system"
            render={({ field }) => (
              <Select value={field.value} onValueChange={(v) => field.onChange(v)}>
                <SelectTrigger>
                  <SelectValue placeholder="اختر الجهاز أو العضو" />
                </SelectTrigger>
                <SelectContent>
                  {Object.entries(analysisBySystem).map(([k, v]) => (
                    <SelectItem key={k} value={k}>{v.label}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            )}
          />
          {errors.system && <p className="text-red-500 text-sm mt-1">{errors.system.message}</p>}
        </div>

        <div>
          <Label>نوع التحليل (من النظام المختار)</Label>
          <Controller
            control={control}
            name="testType"
            render={({ field }) => (
              <Select value={field.value} onValueChange={(v) => field.onChange(v)}>
                <SelectTrigger>
                  <SelectValue placeholder={watchedSystem ? 'اختر نوع التحليل' : 'اختر الجهاز أولاً'} />
                </SelectTrigger>
                <SelectContent>
                  {systemTests.map((t) => (
                    <SelectItem key={t.value} value={t.value}>{t.label}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            )}
          />
          {errors.testType && <p className="text-red-500 text-sm mt-1">{errors.testType.message}</p>}
        </div>

        <div>
          <Label>نوع العينة المفضل</Label>
          <Controller
            control={control}
            name="sampleType"
            render={({ field }) => (
              <Select value={field.value} onValueChange={(v) => field.onChange(v)}>
                <SelectTrigger>
                  <SelectValue placeholder="اختر نوع العينة" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="venous">دم وريدي</SelectItem>
                  <SelectItem value="arterial">دم شرياني</SelectItem>
                  <SelectItem value="capillary">دم شعيري</SelectItem>
                  <SelectItem value="plasma">بلازما</SelectItem>
                  <SelectItem value="serum">مصل</SelectItem>
                  <SelectItem value="morning">بول صباحي</SelectItem>
                  <SelectItem value="random">بول عشوائي</SelectItem>
                  <SelectItem value="24hour">بول 24 ساعة</SelectItem>
                  <SelectItem value="stool">براز</SelectItem>
                  <SelectItem value="sputum">بلغم</SelectItem>
                  <SelectItem value="swab">مسحة</SelectItem>
                  <SelectItem value="biopsy">خزعة</SelectItem>
                  <SelectItem value="other">أخرى</SelectItem>
                </SelectContent>
              </Select>
            )}
          />
          {errors.sampleType && <p className="text-red-500 text-sm mt-1">{errors.sampleType.message}</p>}
        </div>

        <div>
          <Label>تاريخ أخذ العينة</Label>
          <Controller
            control={control}
            name="sampleDate"
            render={({ field }) => (
              <Input type="date" value={field.value} onChange={field.onChange} />
            )}
          />
          {errors.sampleDate && <p className="text-red-500 text-sm mt-1">{errors.sampleDate.message}</p>}
        </div>

        <div>
          <Label>تاريخ استلام العينة</Label>
          <Controller
            control={control}
            name="receivedDate"
            render={({ field }) => <Input type="date" value={field.value} onChange={field.onChange} />}
          />
        </div>

        <div>
          <Label title="حدد أولوية إنجاز التحليل">مستوى الأولوية</Label>
          <Controller
            control={control}
            name="urgencyLevel"
            render={({ field }) => (
              <Select value={field.value} onValueChange={(v) => field.onChange(v)}>
                <SelectTrigger>
                  <SelectValue placeholder="اختر مستوى الأولوية" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="critical"><Badge variant="destructive" className="mr-2">طارئ</Badge> نتائج فورية</SelectItem>
                  <SelectItem value="urgent"><Badge className="bg-amber-500 mr-2">عاجل</Badge> نتائج سريعة</SelectItem>
                  <SelectItem value="normal"><Badge className="bg-blue-500 mr-2">عادي</Badge> نتائج روتينية</SelectItem>
                </SelectContent>
              </Select>
            )}
          />
        </div>

        <div className="md:col-span-3">
          <Label>فني المختبر المسؤول</Label>
          <Controller
            control={control}
            name="labTechnician"
            render={({ field }) => <Input placeholder="اسم فني المختبر" value={field.value} onChange={field.onChange} />}
          />
          {errors.labTechnician && <p className="text-red-500 text-sm mt-1">{errors.labTechnician.message}</p>}
        </div>

        <div className="md:col-span-3">
          <Label>ملاحظات</Label>
          <Controller
            control={control}
            name="notes"
            render={({ field }) => (
              <textarea rows={3} className="w-full p-2 rounded-md border" placeholder="ملاحظات إضافية" value={field.value} onChange={field.onChange} />
            )}
          />
        </div>

        {/* إضافة / بحث عن تحاليل إضافية */}
        <div className="md:col-span-3 border-t pt-4">
          <div className="flex items-center gap-3">
            <IconSearch className="h-5 w-5 text-slate-500" />
            <Input placeholder="ابحث عن تحليل لإضافته (مثلاً: سكر، ALT، HIV)" value={query} onChange={(e) => setQuery(e.target.value)} />
            <Popover>
              <PopoverTrigger>
                <Button variant="ghost" className="ml-auto">قائمة سريعة</Button>
              </PopoverTrigger>
              <PopoverContent>
                <div className="max-h-60 overflow-auto">
                  {ALL_TESTS.slice(0, 80).map((t) => (
                    <div key={t.value} className="flex items-center justify-between p-2 hover:bg-slate-50">
                      <div>{t.label} <span className="text-xs text-slate-400">({analysisBySystem[t.system].label})</span></div>
                      <Button size="sm" onClick={() => addAdditional({ value: t.value, label: t.label })}>
                        <IconPlus className="h-4 w-4" />
                      </Button>
                    </div>
                  ))}
                </div>
              </PopoverContent>
            </Popover>
          </div>

          {query && (
            <div className="mt-3 grid grid-cols-1 md:grid-cols-2 gap-2">
              {searchResults.length ? (
                searchResults.map((s) => (
                  <div key={s.value} className="flex items-center justify-between p-2 border rounded-md">
                    <div>
                      <div className="font-medium">{s.label}</div>
                      <div className="text-xs text-slate-500">{analysisBySystem[s.system].label}</div>
                    </div>
                    <div className="flex gap-2">
                      <Button size="sm" onClick={() => addAdditional({ value: s.value, label: s.label })}>
                        <IconPlus className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                ))
              ) : (
                <div className="text-slate-500">لا توجد نتائج بحث</div>
              )}
            </div>
          )}

          {/* عرض التحاليل المضافة */}
          <div className="mt-4">
            <div className="flex items-center justify-between">
              <div className="font-semibold">التحاليل المضافة</div>
              <div className="text-sm text-slate-500">يمكن تعديل القائمة أو حذف عناصر</div>
            </div>

            <div className="mt-2 grid gap-2">
              {(watchedAdditional || []).map((t) => (
                <div key={t.value} className="flex items-center justify-between p-2 border rounded-md">
                  <div>
                    <div className="font-medium">{t.label}</div>
                    <div className="text-xs text-slate-400">{ALL_TESTS.find((x) => x.value === t.value)?.system ? analysisBySystem[ALL_TESTS.find((x) => x.value === t.value)!.system].label : ''}</div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Button size="sm" variant="destructive" onClick={() => removeAdditional(t.value)}>
                      <IconTrash className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

      </div>

      <div className="flex items-center gap-3">
        <Button type="submit" className="flex items-center gap-2"><IconSave className="h-4 w-4" /> حفظ</Button>
        <Button type="button" variant="ghost" onClick={() => {
          // quick export preview
          const payload = {
            system: watchedSystem,
            testType: watchedTest,
            sampleDate: watch('sampleDate'),
            receivedDate: watch('receivedDate'),
            sampleType: watch('sampleType'),
            urgencyLevel: watch('urgencyLevel'),
            labTechnician: watch('labTechnician'),
            notes: watch('notes'),
            additionalTests: watchedAdditional || [],
          };
          // copy to clipboard
          navigator.clipboard?.writeText(JSON.stringify(payload, null, 2));
          alert('تم نسخ المعاينة JSON إلى الحافظة');
        }}>نسخ معاينة JSON</Button>

        <div className="ml-auto text-sm text-slate-500">{isDirty ? 'تعديلات غير محفوظة' : 'لا تغييرات'}</div>
      </div>
    </form>
  );
}
