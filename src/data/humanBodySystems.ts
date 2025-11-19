export interface HumanBodySystem {
  id: string;
  name: {
    en: string;
    ar: string;
  };
  definition: {
    en: string;
    ar: string;
  };
  mainOrgans: {
    en: string[];
    ar: string[];
  };
  structureAndFunction: {
    en: string;
    ar: string;
  };
  mechanisms: {
    en: string;
    ar: string;
  };
  keyMeasurements: {
    en: string[];
    ar: string[];
  };
  commonTests: {
    en: string[];
    ar: string[];
  };
  commonDisorders: {
    en: string[];
    ar: string[];
  };
  emergencySigns: {
    en: string[];
    ar: string[];
  };
  teachingMethod: {
    en: string;
    ar: string;
  };
  analogy: {
    en: string;
    ar: string;
  };
  quickQuestions: {
    en: string[];
    ar: string[];
  };
}

export const humanBodySystems: HumanBodySystem[] = [
  {
    id: "nervous",
    name: {
      en: "Nervous System",
      ar: "الجهاز العصبي"
    },
    definition: {
      en: "The control and coordination network that processes sensory input, generates motor output, and maintains homeostasis.",
      ar: "شبكة التحكم والتنسيق التي تعالج المدخلات الحسية، وتولد المخرجات الحركية، وتحافظ على التوازن الداخلي."
    },
    mainOrgans: {
      en: [
        "Brain (cerebrum, cerebellum, brainstem)",
        "Spinal cord",
        "Cranial and peripheral nerves",
        "Autonomic system (sympathetic/parasympathetic)"
      ],
      ar: [
        "الدماغ (القشرة المخية، خلف الدماغ، جذع الدماغ)",
        "النخاع الشوكي",
        "الأعصاب الجمجمية والمحيطية",
        "الجهاز الذاتي (الودي/القابل للتباهي)"
      ]
    },
    structureAndFunction: {
      en: "The nervous system is divided into the central nervous system (CNS: brain and spinal cord) and the peripheral nervous system (PNS: cranial and spinal nerves). It coordinates all voluntary and involuntary actions through electrical impulses.",
      ar: "ينقسم الجهاز العصبي إلى الجهاز العصبي المركزي (الدماغ والنخاع الشوكي) والجهاز العصبي المحيطي (الأعصاب الجمجمية والشوكية). ينسق جميع الأفعال الإرادية وغير الإرادية من خلال السيالات الكهربائية."
    },
    mechanisms: {
      en: "Sensory receptors → afferent nerves → brain/spinal centers → efferent nerves → muscles/glands",
      ar: "مستقبلات حسية → أعصاب واردة → مراكز الدماغ/النخاع الشوكي → أعصاب صادرة → عضلات/غدد"
    },
    keyMeasurements: {
      en: [
        "Glasgow Coma Scale (GCS): 15 (normal)",
        "Reflexes: 2+ (normal)",
        "Muscle strength: 5/5 (normal)",
        "Nerve conduction velocity: varies by nerve"
      ],
      ar: [
        "مقياس غلاسكو للغيبوبة (GCS): 15 (طبيعي)",
        "الانعكاسات: 2+ (طبيعي)",
        "قوة العضلات: 5/5 (طبيعي)",
        "سرعة توصيل الأعصاب: تختلف حسب العصب"
      ]
    },
    commonTests: {
      en: [
        "Neurological exam",
        "EEG (Electroencephalogram)",
        "MRI/CT brain & spine",
        "Nerve conduction studies",
        "Lumbar puncture"
      ],
      ar: [
        "الفحص العصبي",
        "التسجيل الكهربائي للدماغ (EEG)",
        "الرنين المغناطيسي/الأشعة المقطعية للدماغ والنخاع",
        "دراسات توصيل الأعصاب",
        "خزعة القناة الشوكية"
      ]
    },
    commonDisorders: {
      en: [
        "Stroke (CVA)",
        "Epilepsy",
        "Multiple sclerosis",
        "Diabetic neuropathy",
        "Dementia"
      ],
      ar: [
        "السكتة الدماغية (CVA)",
        "الصرع",
        "التصلب المتعدد",
        "الاعتلال العصبي السكري",
        "الخرف"
      ]
    },
    emergencySigns: {
      en: [
        "Sudden unilateral weakness",
        "Speech loss or difficulty",
        "Worst headache ever experienced",
        "Loss of consciousness",
        "Seizures"
      ],
      ar: [
        "ضعف جانبي مفاجئ",
        "فقدان الكلام أو صعوبة في الكلام",
        "أسوأ صداع في الحياة",
        "فقدان الوعي",
        "نوبات تشنجية"
      ]
    },
    teachingMethod: {
      en: "Draw a 3-layer diagram: sensory → integrative → motor; demonstrate knee reflex and balance test (Romberg).",
      ar: "ارسم مخططًا من 3 طبقات: حسي → متكامل → حركي؛ أظهر انعكاس الركبة واختبار التوازن (رومبرغ)."
    },
    analogy: {
      en: "A central control board connecting sensors to motors.",
      ar: "لوحة تحكم مركزية تربط المستشعرات بالمحركات."
    },
    quickQuestions: {
      en: [
        "Differentiate somatic vs autonomic systems.",
        "What is the early sign of stroke?",
        "Which part of the brain controls balance?"
      ],
      ar: [
        "ما الفرق بين الأنظمة الجسدية والذاتية؟",
        "ما هي العلامة المبكرة للسكتة الدماغية؟",
        "أي جزء من الدماغ يتحكم في التوازن؟"
      ]
    }
  },
  {
    id: "cardiovascular",
    name: {
      en: "Cardiovascular System",
      ar: "الجهاز القلبي الوعائي"
    },
    definition: {
      en: "A pump (heart) and network of vessels that transport oxygen and nutrients while removing waste.",
      ar: "مضخة (القلب) وشبكة من الأوعية التي تنقل الأكسجين والمواد الغذائية بينما تزيل النفايات."
    },
    mainOrgans: {
      en: [
        "Heart (atria, ventricles, valves)",
        "Arteries",
        "Veins",
        "Capillaries",
        "Blood"
      ],
      ar: [
        "القلب (الأذينين، البطينين، الصمامات)",
        "الشرايين",
        "الأوردة",
        "الشعيرات الدموية",
        "الدم"
      ]
    },
    structureAndFunction: {
      en: "The cardiovascular system consists of the heart, blood vessels, and blood. It circulates blood throughout the body, delivering oxygen and nutrients to tissues and removing waste products.",
      ar: "يتكون الجهاز القلبي الوعائي من القلب والأوعية الدموية والدم. ينقل الدم في جميع أنحاء الجسم، ويقوم بتوصيل الأكسجين والمواد الغذائية إلى الأنسجة وإزالة المنتجات الضارة."
    },
    mechanisms: {
      en: "Atrium → ventricle → arteries → capillaries → veins → heart; two circuits (systemic & pulmonary).",
      ar: "الأذين → البطين → الشرايين → الشعيرات الدموية → الأوردة → القلب؛ دائرتان (الدورة العامة والدورة الرئوية)."
    },
    keyMeasurements: {
      en: [
        "Blood pressure: 120/80 mmHg (normal)",
        "Heart rate: 60–100 bpm (resting)",
        "Oxygen saturation: >94%",
        "Cardiac output: 5 L/min"
      ],
      ar: [
        "ضغط الدم: 120/80 مم زئبق (طبيعي)",
        "معدل ضربات القلب: 60–100 نبضة في الدقيقة (في الراحة)",
        "تشبع الأكسجين: >94%",
        "ناتج القلب: 5 لتر/دقيقة"
      ]
    },
    commonTests: {
      en: [
        "ECG (Electrocardiogram)",
        "Echocardiogram",
        "Cardiac enzymes (troponin)",
        "Cardiac catheterization",
        "Blood pressure monitoring"
      ],
      ar: [
        "التسجيل الكهربائي للقلب (ECG)",
        "الصدى القلبي",
        "إنزيمات القلب (تروبونين)",
        "قسطرة القلب",
        "مراقبة ضغط الدم"
      ]
    },
    commonDisorders: {
      en: [
        "Atherosclerosis",
        "Angina",
        "Heart attack (Myocardial infarction)",
        "Heart failure",
        "Arrhythmias",
        "Valvular disease"
      ],
      ar: [
        "تصلب الشرايين",
        "الذبحة الصدرية",
        "النوبة القلبية (梗塞)",
        "فشل القلب",
        "اضطرابات الإيقاع",
        "أمراض الصمامات"
      ]
    },
    emergencySigns: {
      en: [
        "Chest pain with sweating/nausea",
        "Acute shortness of breath",
        "Fainting (syncope)",
        "Severe palpitations",
        "Cyanosis (bluish skin)"
      ],
      ar: [
        "ألم في الصدر مع التعرق/الغثيان",
        "ضيق تنفس حاد",
        "الإغماء",
        "نوبات نبضات قلب شديدة",
        "الزرقة (لون الجلد المزرق)"
      ]
    },
    teachingMethod: {
      en: "Use two-colored flow arrows for the two circulations; valve model with flaps.",
      ar: "استخدم أسهم تدفق ملونة لتمثيل الدورتين؛ نموذج صمام مع أوراق."
    },
    analogy: {
      en: "A pressurized irrigation system with a pump and return valves.",
      ar: "نظام ري تحت الضغط مع مضخة وصمامات عودة."
    },
    quickQuestions: {
      en: [
        "Why is arterial pressure higher than venous?",
        "What does elevated troponin indicate?",
        "Differentiate systolic vs diastolic pressure."
      ],
      ar: [
        "لماذا يكون ضغط الشرايين أعلى من ضغط الأوردة؟",
        "ماذا يشير ارتفاع مستوى التروبونين؟",
        "ما الفرق بين الضغط الانقباضي والانبساطي؟"
      ]
    }
  },
  {
    id: "respiratory",
    name: {
      en: "Respiratory System",
      ar: "الجهاز التنفسي"
    },
    definition: {
      en: "A system of organs that facilitates gas exchange (O₂/CO₂), maintains pH balance, and filters air.",
      ar: "نظام من الأعضاء يسهل تبادل الغازات (الأكسجين/ثاني أكسيد الكربون)، ويحافظ على توازن الحموضة، ويرشح الهواء."
    },
    mainOrgans: {
      en: [
        "Nose",
        "Pharynx",
        "Larynx",
        "Trachea",
        "Bronchi",
        "Lungs",
        "Alveoli",
        "Capillaries"
      ],
      ar: [
        "الأنف",
        "البلعوم",
        "الحنجرة",
        "القصبة الهوائية",
        "القصيبات",
        "الرئتان",
        "الحويصلات الهوائية",
        "الشعيرات الدموية"
      ]
    },
    structureAndFunction: {
      en: "The respiratory system includes the airways, lungs, and respiratory muscles. It facilitates oxygen intake and carbon dioxide removal through ventilation and gas exchange in the alveoli.",
      ar: "يتضمن الجهاز التنفسي المسالك الهوائية والرئتين وعضلات التنفس. يسهل امتصاص الأكسجين وإزالة ثاني أكسيد الكربون من خلال التهوية وتبادل الغازات في الحويصلات الهوائية."
    },
    mechanisms: {
      en: "Inhalation → gas exchange in alveoli → oxygenation of blood → exhalation of CO₂",
      ar: "الاستنشاق → تبادل الغازات في الحويصلات الهوائية → أكسجة الدم → الزفير لثاني أكسيد الكربون"
    },
    keyMeasurements: {
      en: [
        "Respiratory rate: 12–20/min (adults)",
        "Oxygen saturation (SpO₂): >94%",
        "Arterial blood gas: PaO₂ 80–100 mmHg, PaCO₂ 35–45 mmHg",
        "Peak expiratory flow rate: varies by age/sex"
      ],
      ar: [
        "معدل التنفس: 12–20/دقيقة (للبالغين)",
        "تشبع الأكسجين (SpO₂): >94%",
        "غاز الدم الشرياني: PaO₂ 80–100 مم زئبق، PaCO₂ 35–45 مم زئبق",
        "معدل تدفق الزفير الذروي: يختلف حسب العمر والجنس"
      ]
    },
    commonTests: {
      en: [
        "Chest X-ray",
        "CT scan",
        "Spirometry (FEV1/FVC)",
        "Arterial blood gas (ABG)",
        "Bronchoscopy"
      ],
      ar: [
        "الأشعة السينية للصدر",
        "الأشعة المقطعية",
        "قياس وظائف الرئة (FEV1/FVC)",
        "غاز الدم الشرياني (ABG)",
        "القصبة الهوائية"
      ]
    },
    commonDisorders: {
      en: [
        "Asthma",
        "COPD (Chronic Obstructive Pulmonary Disease)",
        "Pneumonia",
        "Pulmonary fibrosis",
        "Pulmonary embolism"
      ],
      ar: [
        "الربو",
        "الانسداد الرئوي المزمن (COPD)",
        "الالتهاب الرئوي",
        "التليف الرئوي",
        "الانصمام الرئوي"
      ]
    },
    emergencySigns: {
      en: [
        "Severe shortness of breath",
        "Cyanosis (bluish lips/fingertips)",
        "Inability to speak in full sentences",
        "Use of accessory muscles for breathing",
        "Confusion or drowsiness"
      ],
      ar: [
        "ضيق تنفس شديد",
        "الزرقة (شفاه أو أطراف أصابع زرقاء)",
        "عدم القدرة على التحدث بجمل كاملة",
        "استخدام العضلات المساعدة في التنفس",
        "الحيرة أو النعاس"
      ]
    },
    teachingMethod: {
      en: "Draw bronchial tree and grape-like alveoli; use balloon inflation to explain elasticity.",
      ar: "ارسم شجرة القصيبات وحويصلات هوائية شبيهة بالعنب؛ استخدم نفخ البالون لشرح المطيلية."
    },
    analogy: {
      en: "A bellows system that exchanges fresh air for stale air.",
      ar: "نظام منفاخ يتبادل الهواء النقي بالهواء العفون."
    },
    quickQuestions: {
      en: [
        "Why does SpO₂ drop in pneumonia?",
        "Differentiate restrictive vs obstructive lung disease.",
        "What is the function of surfactant?"
      ],
      ar: [
        "لماذا ينخفض SpO₂ في الالتهاب الرئوي؟",
        "ما الفرق بين أمراض الرئة الانسدادية والمقيدة؟",
        "ما وظيفة المادة الفعالة سطحياً؟"
      ]
    }
  },
  {
    id: "digestive",
    name: {
      en: "Digestive System",
      ar: "الجهاز الهضمي"
    },
    definition: {
      en: "A system of organs that breaks down food into nutrients, absorbs them, and eliminates waste.",
      ar: "نظام من الأعضاء يحلل الطعام إلى مواد غذائية، ويمتصها، ويطرد النفايات."
    },
    mainOrgans: {
      en: [
        "Mouth",
        "Teeth",
        "Salivary glands",
        "Esophagus",
        "Stomach",
        "Liver",
        "Gallbladder",
        "Pancreas",
        "Small intestine",
        "Large intestine",
        "Rectum"
      ],
      ar: [
        "الفم",
        "الأسنان",
        "الغدد اللعابية",
        "المريء",
        "المعدة",
        "الكبد",
        "المرارة",
        "البنكرياس",
        "الأمعاء الدقيقة",
        "الأمعاء الغليظة",
        "المستقيم"
      ]
    },
    structureAndFunction: {
      en: "The digestive system processes food through mechanical and chemical breakdown, absorption of nutrients, and elimination of waste. It includes the gastrointestinal tract and accessory organs.",
      ar: "يعالج الجهاز الهضمي الطعام من خلال التكسير الميكانيكي والكيميائي، وامتصاص المواد الغذائية، وإزالة النفايات. يتضمن الجهاز الهضمي القناة الهضمية والأعضاء المساعدة."
    },
    mechanisms: {
      en: "Ingestion → mechanical breakdown → chemical digestion → absorption → elimination",
      ar: "ابتلاع → تكسير ميكانيكي → هضم كيميائي → امتصاص → إخراج"
    },
    keyMeasurements: {
      en: [
        "Liver enzymes (ALT/AST): 5–40 U/L",
        "Bilirubin: 0.3–1.2 mg/dL",
        "Amylase: 23–85 U/L",
        "Lipase: 10–70 U/L",
        "Stool frequency: 3 times/week to 3 times/day"
      ],
      ar: [
        "إنزيمات الكبد (ALT/AST): 5–40 وحدة/لتر",
        "البيليروبين: 0.3–1.2 ملغ/دل",
        "الأميليز: 23–85 وحدة/لتر",
        "الليباز: 10–70 وحدة/لتر",
        "تكرار البراز: 3 مرات/أسبوع إلى 3 مرات/يوم"
      ]
    },
    commonTests: {
      en: [
        "Endoscopy (EGD, colonoscopy)",
        "Liver function tests",
        "Amylase/lipase",
        "Ultrasound/CT abdomen",
        "H. pylori test"
      ],
      ar: [
        "المنظار (EGD، التنظير القولي)",
        "اختبارات وظائف الكبد",
        "الأميليز/الليباز",
        "المسح بالموجات فوق الصوتية/الأشعة المقطعية للبطن",
        "اختبار H. pylori"
      ]
    },
    commonDisorders: {
      en: [
        "GERD (Gastroesophageal Reflux Disease)",
        "Peptic ulcer",
        "Gallstones",
        "Pancreatitis",
        "Liver cirrhosis",
        "Inflammatory bowel disease (IBD)"
      ],
      ar: [
        "مرض الجزر المعدي المريئي (GERD)",
        "القرحة الهضمية",
        "الحصى المرارية",
        "التهاب البنكرياس",
        "تليف الكبد",
        "مرض الأمعاء الالتهابي (IBD)"
      ]
    },
    emergencySigns: {
      en: [
        "Severe abdominal pain",
        "Vomiting blood (hematemesis)",
        "Black/tarry stools (melena)",
        "Jaundice (yellowing of skin/eyes)",
        "Severe diarrhea with dehydration"
      ],
      ar: [
        "ألم بطني شديد",
        "تقيؤ الدم (هيماتيميزيس)",
        "براز أسود/قاتم (ميلينا)",
        "اليرقان (اصفرار الجلد/العيون)",
        "إسهال شديد مع الجفاف"
      ]
    },
    teachingMethod: {
      en: "Flowchart: cut → acid → enzymes → absorb; demonstrate with model digestive tract.",
      ar: "مخطط تدفق: تقطيع → حمض → إنزيمات → امتصاص؛ أظهر باستخدام نموذج الجهاز الهضمي."
    },
    analogy: {
      en: "A food processing factory with conveyor belts, chemical reactors, and waste disposal.",
      ar: "مصنع لمعالجة الطعام مع أحزمة نقل، ومجاهر كيميائية، ومستودع نفايات."
    },
    quickQuestions: {
      en: [
        "Where is iron absorbed?",
        "Why does jaundice cause yellow skin?",
        "Differentiate small vs large intestine functions."
      ],
      ar: [
        "أين يمتص الحديد؟",
        "لماذا يسبب اليرقان اصفرار الجلد؟",
        "ما الفرق بين وظائف الأمعاء الدقيقة والغليظة؟"
      ]
    }
  },
  {
    id: "urinary",
    name: {
      en: "Urinary System",
      ar: "الجهاز البولي"
    },
    definition: {
      en: "A system that filters waste from blood, regulates fluid/electrolyte balance, and produces urine.",
      ar: "نظام يرشح النفايات من الدم، ويضبط توازن السوائل والأملاح، وينتج البول."
    },
    mainOrgans: {
      en: [
        "Kidneys",
        "Renal pelvis",
        "Ureters",
        "Bladder",
        "Urethra"
      ],
      ar: [
        "الكلى",
        "الحوض الكلوي",
        "الحالبين",
        "المثانة",
        "الإحليل"
      ]
    },
    structureAndFunction: {
      en: "The urinary system filters blood through nephrons in the kidneys, reabsorbs essential substances, and excretes waste as urine. It also regulates blood pressure and produces hormones.",
      ar: "يرشح الجهاز البولي الدم من خلال nephrons في الكلى، ويُعيد امتصاص المواد الأساسية، ويُخرج النفايات كبول. كما ينظم ضغط الدم ويُنتج الهرمونات."
    },
    mechanisms: {
      en: "Filtration in glomerulus → reabsorption in tubules → secretion → urine formation → excretion",
      ar: "الترشيح في الكبيبة → إعادة الامتصاص في القنوات → الإفراز → تكوين البول → الإخراج"
    },
    keyMeasurements: {
      en: [
        "Creatinine: 0.6–1.2 mg/dL",
        "BUN (Blood Urea Nitrogen): 7–20 mg/dL",
        "eGFR: >60 mL/min/1.73 m²",
        "Urine output: 800–2000 mL/day",
        "Urine specific gravity: 1.003–1.030"
      ],
      ar: [
        "الكرياتينين: 0.6–1.2 ملغ/دل",
        "النيتروجين اليوري في الدم (BUN): 7–20 ملغ/دل",
        "معدل الترشيح الكبيبي المحسوب (eGFR): >60 مل/دقيقة/1.73 م²",
        "إخراج البول: 800–2000 مل/يوم",
        "كثافة البول النوعية: 1.003–1.030"
      ]
    },
    commonTests: {
      en: [
        "Urinalysis",
        "Renal function tests",
        "Kidney/bladder ultrasound",
        "CT scan for stones",
        "Urine culture"
      ],
      ar: [
        "تحليل البول",
        "اختبارات وظائف الكلى",
        "المسح بالموجات فوق الصوتية للكلى والمثانة",
        "الأشعة المقطعية للحصى",
        "زراعة البول"
      ]
    },
    commonDisorders: {
      en: [
        "Urinary tract infection (UTI)",
        "Kidney stones",
        "Acute/chronic renal failure",
        "Glomerulonephritis",
        "Polycystic kidney disease"
      ],
      ar: [
        "العدوى البولية (UTI)",
        "حصى الكلى",
        "فشل كلوي حاد/مزمن",
        "التهاب الكبيبات الكلوية",
        "مرض الكلى المتعدد الكيسات"
      ]
    },
    emergencySigns: {
      en: [
        "Severe flank pain",
        "Decreased urine output",
        "Blood in urine (hematuria)",
        "Severe swelling (edema)",
        "Confusion in kidney patients"
      ],
      ar: [
        "ألم شديد في الخاصرة",
        "انخفاض إخراج البول",
        "دم في البول (هيماتوريا)",
        "تورم شديد (وذمة)",
        "حيرة عند مرضى الكلى"
      ]
    },
    teachingMethod: {
      en: "Water purification plant analogy with salt/water control circuits; demonstrate with kidney model.",
      ar: "تشبيه محطة تنقية المياه مع دوائر التحكم بالأملاح/الماء؛ أظهر باستخدام نموذج الكلى."
    },
    analogy: {
      en: "A water purification and recycling plant with filtration and waste removal systems.",
      ar: "محطة تنقية وإعادة تدوير المياه مع أنظمة الترشيح وإزالة النفايات."
    },
    quickQuestions: {
      en: [
        "What does a low eGFR indicate?",
        "Relation between hypertension and kidney disease?",
        "Why do UTIs cause burning urination?"
      ],
      ar: [
        "ماذا يشير انخفاض eGFR؟",
        "العلاقة بين ارتفاع ضغط الدم وأمراض الكلى؟",
        "لماذا تسبب العدوى البولية حرقان عند التبول؟"
      ]
    }
  },
  {
    id: "musculoskeletal",
    name: {
      en: "Musculoskeletal System",
      ar: "الجهاز العضلي الهيكلي"
    },
    definition: {
      en: "A system of bones, muscles, and connective tissues that provides support, movement, and protection.",
      ar: "نظام من العظام والعضلات والأنسجة الضامة التي توفر الدعم والحركة والحماية."
    },
    mainOrgans: {
      en: [
        "Bones",
        "Joints",
        "Skeletal muscles",
        "Smooth muscles",
        "Cardiac muscles",
        "Tendons",
        "Ligaments"
      ],
      ar: [
        "العظام",
        "المفاصل",
        "العضلات الهيكلية",
        "العضلات الملساء",
        "عضلات القلب",
        "الأوتار",
        "الرباطات"
      ]
    },
    structureAndFunction: {
      en: "The musculoskeletal system provides structural support, enables movement through muscle contraction, protects internal organs, stores minerals, and produces blood cells in bone marrow.",
      ar: "يوفر الجهاز العضلي الهيكلي الدعم الهيكلي، ويمكن الحركة من خلال انقباض العضلات، ويحمي الأعضاء الداخلية، ويحتفظ بالمعادن، ويُنتج خلايا الدم في نخاع العظم."
    },
    mechanisms: {
      en: "Nerve signal → muscle contraction → tendon pull → bone movement → joint articulation",
      ar: "إشارة عصبية → انقباض عضلي → سحب الوتر → حركة العظم → مفصلة"
    },
    keyMeasurements: {
      en: [
        "Muscle strength: 5/5 (normal)",
        "Range of motion: varies by joint",
        "Bone density (DEXA): T-score > -1",
        "CK (Creatine kinase): 22–198 U/L",
        "Calcium: 8.5–10.2 mg/dL"
      ],
      ar: [
        "قوة العضلات: 5/5 (طبيعي)",
        "مدى الحركة: يختلف حسب المفصل",
        "كثافة العظام (DEXA): نتيجة T > -1",
        "الكرياتين كيناز (CK): 22–198 وحدة/لتر",
        "الكالسيوم: 8.5–10.2 ملغ/دل"
      ]
    },
    commonTests: {
      en: [
        "X-ray/CT/MRI",
        "Bone density scan (DEXA)",
        "CK/CRP levels",
        "Muscle strength & range of motion exam",
        "Joint aspiration"
      ],
      ar: [
        "الأشعة السينية/الأشعة المقطعية/الرنين المغناطيسي",
        "فحص كثافة العظام (DEXA)",
        "مستويات CK/CRP",
        "فحص قوة العضلات ومدى الحركة",
        "خزعة المفصل"
      ]
    },
    commonDisorders: {
      en: [
        "Osteoporosis",
        "Osteoarthritis",
        "Rheumatoid arthritis",
        "Muscle tears",
        "Back pain",
        "Fractures"
      ],
      ar: [
        "هشاشة العظام",
        "التهاب المفاصل التنكسي",
        "التهاب المفاصل الروماتويدي",
        "تمزق العضلات",
        "ألم الظهر",
        "الكسور"
      ]
    },
    emergencySigns: {
      en: [
        "Severe pain after trauma",
        "Inability to move limb",
        "Deformity of bone/joint",
        "Numbness/tingling",
        "Loss of pulse distal to injury"
      ],
      ar: [
        "ألم شديد بعد الإصابة",
        "عدم القدرة على تحريك الطرف",
        "تشوه في العظم/المفصل",
        "خدر/ وخز",
        "فقدان النبض على الجانب البعيد من الإصابة"
      ]
    },
    teachingMethod: {
      en: "Use lever and joint mechanics model; demonstrate range of motion tests.",
      ar: "استخدم نموذج ميكانيكا الرافعة والمفصل؛ أظهر اختبارات مدى الحركة."
    },
    analogy: {
      en: "A construction crane system with steel frame, motors, and cables.",
      ar: "نظام رافعة بناء مع هيكل فولاذي ومحركات وكابلات."
    },
    quickQuestions: {
      en: [
        "How to differentiate nerve pain from muscle pain?",
        "What is the role of calcium in muscle contraction?",
        "Differentiate osteoarthritis from rheumatoid arthritis."
      ],
      ar: [
        "كيف تميز بين ألم الأعصاب وألم العضلات؟",
        "ما دور الكالسيوم في انقباض العضلات؟",
        "ما الفرق بين التهاب المفاصل التنكسي والتهاب المفاصل الروماتويدي؟"
      ]
    }
  },
  {
    id: "lymphatic",
    name: {
      en: "Lymphatic/Immune System",
      ar: "الجهاز اللمفاوي/المناعي"
    },
    definition: {
      en: "A network of vessels, nodes, and organs that defend the body against pathogens and maintain fluid balance.",
      ar: "شبكة من الأوعية والعقد والأعضاء تدافع عن الجسم ضد مسببات الأمراض وتحافظ على توازن السوائل."
    },
    mainOrgans: {
      en: [
        "Lymph vessels",
        "Lymph nodes",
        "Spleen",
        "Bone marrow",
        "Thymus",
        "Tonsils",
        "Immune cells (T-cells, B-cells, macrophages)"
      ],
      ar: [
        "الأوعية اللمفاوية",
        "العقد اللمفاوية",
        "الطحال",
        "نخاع العظم",
        "الغدة الزعترية",
        "اللوزتين",
        "الخلايا المناعية (خلايا T، خلايا B، الخلايا البلعمية)"
      ]
    },
    structureAndFunction: {
      en: "The lymphatic system consists of lymph vessels that collect excess fluid from tissues, lymph nodes that filter pathogens, and lymphoid organs that produce and store immune cells. It works with the immune system to protect the body from infections.",
      ar: "يتكون الجهاز اللمفاوي من الأوعية اللمفاوية التي تجمع السوائل الزائدة من الأنسجة، والعقد اللمفاوية التي ترشح مسببات الأمراض، والأعضاء اللمفاوية التي تنتج وتخزن الخلايا المناعية. يعمل مع الجهاز المناعي لحماية الجسم من العدوى."
    },
    mechanisms: {
      en: "Tissue fluid → lymphatic capillaries → lymph vessels → lymph nodes → filtration → return to bloodstream or immune response activation",
      ar: "سوائل الأنسجة → الشعيرات اللمفاوية → الأوعية اللمفاوية → العقد اللمفاوية → الترشيح → العودة إلى الدورة الدموية أو تنشيط الاستجابة المناعية"
    },
    keyMeasurements: {
      en: [
        "Lymphocyte count: 1,000–4,800 cells/μL",
        "Immunoglobulin levels (IgG, IgA, IgM)",
        "Complement levels (C3, C4)",
        "CD4+/CD8+ T-cell ratio: ~2:1"
      ],
      ar: [
        "عدد الخلايا اللمفاوية: 1,000–4,800 خلية/μL",
        "مستويات الأجسام المضادة (IgG، IgA، IgM)",
        "مستويات المتمم (C3، C4)",
        "نسبة خلايا T CD4+/CD8+: ~2:1"
      ]
    },
    commonTests: {
      en: [
        "Complete blood count (CBC) with differential",
        "Lymph node biopsy",
        "Flow cytometry",
        "Immunoglobulin levels",
        "Complement levels",
        "Lymphocyte subset analysis"
      ],
      ar: [
        "عد خلايا الدم الكامل (CBC) مع التمايز",
        "خزعة العقدة اللمفاوية",
        "القياس الخلوي بالتدفق",
        "مستويات الأجسام المضادة",
        "مستويات المتمم",
        "تحليل مجموعات الخلايا اللمفاوية"
      ]
    },
    commonDisorders: {
      en: [
        "Lymphadenopathy",
        "Lymphoma",
        "Leukemia",
        "Autoimmune diseases (rheumatoid arthritis, lupus)",
        "Immunodeficiency disorders (HIV/AIDS)",
        "Allergies"
      ],
      ar: [
        "تكيس العقد اللمفاوية",
        "الليمفوما",
        "اللوكيميا",
        "أمراض المناعة الذاتية (الروماتويد، الذئبة الحمراء)",
        "اضطرابات نقص المناعة (HIV/AIDS)",
        "الحساسية"
      ]
    },
    emergencySigns: {
      en: [
        "Severe swelling of lymph nodes",
        "High fever with night sweats",
        "Unexplained weight loss",
        "Severe fatigue",
        "Recurrent infections"
      ],
      ar: [
        "تورم شديد في العقد اللمفاوية",
        "حمى عالية مع تعرق ليلي",
        "فقدان وزن غير مبرر",
        "تعب شديد",
        "عدوى متكررة"
      ]
    },
    teachingMethod: {
      en: "Show a drainage and checkpoint map of lymph nodes; demonstrate lymphatic flow with colored water in a model.",
      ar: "أظهر خريطة تصريف ونقاط تفتيش للعقد اللمفاوية؛ أظهر تدفق اللمف بماء ملون في نموذج."
    },
    analogy: {
      en: "A drainage and security system that filters waste and protects against intruders.",
      ar: "نظام تصريف وأمان يرشح النفايات ويحمي من الغزاة."
    },
    quickQuestions: {
      en: [
        "What is the primary function of lymph nodes?",
        "Differentiate between innate and adaptive immunity.",
        "What are the signs of lymphoma?"
      ],
      ar: [
        "ما الوظيفة الأساسية للعقد اللمفاوية؟",
        "ما الفرق بين المناعة الفطرية والمناعة التكيفية؟",
        "ما علامات الليمفوما؟"
      ]
    }
  },
  {
    id: "endocrine",
    name: {
      en: "Endocrine System",
      ar: "الجهاز الصمغي"
    },
    definition: {
      en: "A system of glands that produce and secrete hormones to regulate body functions, growth, and development.",
      ar: "نظام من الغدد تنتج وتفرز الهرمونات لتنظيم وظائف الجسم والنمو والتطور."
    },
    mainOrgans: {
      en: [
        "Pituitary gland",
        "Thyroid gland",
        "Parathyroid glands",
        "Adrenal glands",
        "Pancreas (islets of Langerhans)",
        "Ovaries (in females)",
        "Testes (in males)",
        "Pineal gland",
        "Thymus"
      ],
      ar: [
        "الغدة النخامية",
        "الغدة الدرقية",
        "الغدد جارات الدرقية",
        "الغدد الكظرية",
        "البنكرياس (جزر لانجرهانس)",
        "المبايض (في الإناث)",
        "الخصيتين (في الذكور)",
        "الغدة الصنوبرية",
        "الغدة الزعترية"
      ]
    },
    structureAndFunction: {
      en: "The endocrine system consists of glands that secrete hormones directly into the bloodstream. These hormones act as chemical messengers that regulate metabolism, growth, development, tissue function, reproduction, and mood.",
      ar: "يتكون الجهاز الصمغي من الغدد التي تفرز الهرمونات مباشرة في الدورة الدموية. تعمل هذه الهرمونات ك messengers كيميائية تنظم التمثيل الغذائي، والنمو، والتطور، ووظيفة الأنسجة، والتكاثر، والمزاج."
    },
    mechanisms: {
      en: "Hormone synthesis → secretion → transport in blood → binding to target cell receptors → cellular response",
      ar: " تصنيع الهرمون → الإفراز → النقل في الدم → الارتباط بمستقبلات الخلايا المستهدفة → الاستجابة الخلوية"
    },
    keyMeasurements: {
      en: [
        "TSH: 0.4–4.0 mIU/L",
        "T3: 100–200 ng/dL",
        "T4: 4.5–12.5 μg/dL",
        "Cortisol (morning): 6–23 μg/dL",
        "Insulin: 2–20 μU/mL",
        "Glucose: 70–100 mg/dL (fasting)"
      ],
      ar: [
        "TSH: 0.4–4.0 mIU/L",
        "T3: 100–200 ng/dL",
        "T4: 4.5–12.5 μg/dL",
        "الكورتيزول (الصباح): 6–23 μg/dL",
        "الأنسولين: 2–20 μU/mL",
        "الجلوكوز: 70–100 mg/dL (صيام)"
      ]
    },
    commonTests: {
      en: [
        "TSH, T3, T4 levels",
        "Cortisol and ACTH levels",
        "Insulin and glucose levels",
        "HbA1c",
        "Reproductive hormone panels (FSH, LH, estrogen, testosterone)",
        "Growth hormone stimulation test"
      ],
      ar: [
        "مستويات TSH، T3، T4",
        "مستويات الكورتيزول وACTH",
        "مستويات الأنسولين والجلوكوز",
        "HbA1c",
        "لوحات الهرمونات التناسلية (FSH، LH، الاستروجين، التستوستيرون)",
        "اختبار تحفيز هرمون النمو"
      ]
    },
    commonDisorders: {
      en: [
        "Diabetes mellitus",
        "Hypothyroidism/Hyperthyroidism",
        "Cushing's syndrome/Addison's disease",
        "Polycystic ovary syndrome (PCOS)",
        "Growth hormone deficiency",
        "Hyperparathyroidism"
      ],
      ar: [
        "داء السكري",
        "نقص/فرط نشاط الغدة الدرقية",
        "متلازمة كوشينغ/مرض أديسون",
        "متلازمة تكيس المبيض (PCOS)",
        "نقص هرمون النمو",
        "فرط نشاط الغدد جارات الدرقية"
      ]
    },
    emergencySigns: {
      en: [
        "Severe hypoglycemia (confusion, sweating, palpitations)",
        "Diabetic ketoacidosis (nausea, vomiting, abdominal pain, fruity breath)",
        "Adrenal crisis (severe weakness, low blood pressure, dehydration)",
        "Thyroid storm (high fever, rapid heart rate, confusion)"
      ],
      ar: [
        "نقص سكر الدم الشديد (حيرة، تعرق، نبضات قلب)",
        "الكيتوز الحمضي السكري (غثيان، قيء، ألم بطني، رائحة فواكه)",
        "أزمة الغدة الكظرية (ضعف شديد، ضغط دم منخفض، جفاف)",
        "عاصفة الغدة الدرقية (حمى عالية، معدل ضربات قلب سريع، حيرة)"
      ]
    },
    teachingMethod: {
      en: "Hormone postal network analogy - glands sending messages to distant organs; demonstrate with hormone model kits.",
      ar: "تشبيه الشبكة البريدية للهرمونات - الغدد ترسل رسائل إلى الأعضاء البعيدة؛ أظهر باستخدام مجموعات نماذج الهرمونات."
    },
    analogy: {
      en: "A hormone postal network with glands as post offices sending chemical messages to target organs.",
      ar: "شبكة بريدية هرمونية مع الغدد كمكاتب بريدية ترسل رسائل كيميائية للأعضاء المستهدفة."
    },
    quickQuestions: {
      en: [
        "Differentiate between endocrine and exocrine glands.",
        "What is the role of the pituitary gland?",
        "How does insulin regulate blood glucose?"
      ],
      ar: [
        "ما الفرق بين الغدد الصمغية والغدد الصمغية الخارجية؟",
        "ما دور الغدة النخامية؟",
        "كيف ينظم الأنسولين الجلوكوز في الدم؟"
      ]
    }
  },
  {
    id: "integumentary",
    name: {
      en: "Integumentary System",
      ar: "الجهاز الجلدي"
    },
    definition: {
      en: "The skin and its appendages (hair, nails, sweat and oil glands) that protect the body and regulate temperature.",
      ar: "الجلد وملحقاته (الشعر، الأظافر، الغدد العرقية والزيتية) التي تحمي الجسم وتنظم درجة الحرارة."
    },
    mainOrgans: {
      en: [
        "Skin (epidermis, dermis, hypodermis)",
        "Hair",
        "Nails",
        "Sweat glands",
        "Sebaceous glands",
        "Hair follicles"
      ],
      ar: [
        "الجلد (الطبقة Horny، الجلد الحقيقي، الطبقة تحت الجلدية)",
        "الشعر",
        "الأظافر",
        "الغدد العرقية",
        "الغدد الدهنية",
        "جريبات الشعر"
      ]
    },
    structureAndFunction: {
      en: "The integumentary system consists of the skin and its appendages. It provides protection against pathogens, UV radiation, and dehydration, regulates body temperature, and enables sensation through nerve endings.",
      ar: "يتكون الجهاز الجلدي من الجلد وملحقاته. يوفر الحماية ضد مسببات الأمراض، وأشعة UV، والجفاف، وينظم درجة حرارة الجسم، ويمكن الإحساس من خلال نهايات الأعصاب."
    },
    mechanisms: {
      en: "Physical barrier → immune defense → temperature regulation (sweating/vasoconstriction) → sensation → vitamin D synthesis",
      ar: "حاجز جسدي → دفاع مناعي → تنظيم درجة الحرارة (التعرق/تقلص الأوعية) → الإحساس → تصنيع فيتامين D"
    },
    keyMeasurements: {
      en: [
        "Skin temperature: 32–35°C",
        "Skin pH: 4.5–6.5",
        "Skin thickness: 0.5–4 mm",
        "Daily water loss through skin: 300–500 mL",
        "Vitamin D level: 30–100 ng/mL"
      ],
      ar: [
        "درجة حرارة الجلد: 32–35°C",
        "pH الجلد: 4.5–6.5",
        "سماكة الجلد: 0.5–4 مم",
        "فقدان الماء اليومي عبر الجلد: 300–500 مل",
        "مستوى فيتامين D: 30–100 نانوجرام/مل"
      ]
    },
    commonTests: {
      en: [
        "Skin biopsy",
        "Patch testing for allergies",
        "Dermoscopy",
        "Skin culture",
        "Vitamin D level",
        "Skin allergy tests"
      ],
      ar: [
        "خزعة الجلد",
        "اختبارات لاصقة للحساسية",
        "المناظير الجلدي",
        "زراعة الجلد",
        "مستوى فيتامين D",
        "اختبارات حساسية الجلد"
      ]
    },
    commonDisorders: {
      en: [
        "Eczema (atopic dermatitis)",
        "Psoriasis",
        "Acne",
        "Skin cancer (melanoma, basal cell carcinoma)",
        "Fungal infections (athlete's foot)",
        "Burns"
      ],
      ar: [
        "الإكزيما (التهاب الجلد التأتبي)",
        "الصدفية",
        "الحبوب",
        "سرطان الجلد (الملانوما، سرطان الخلايا القاعدية)",
        "العدوى الفطرية (قدم الرياضي)",
        "الحرق"
      ]
    },
    emergencySigns: {
      en: [
        "Severe burns covering >10% of body surface",
        "Signs of infection (fever, red streaking, pus)",
        "Severe allergic reaction (swelling, difficulty breathing)",
        "Suspicious skin lesions changing in size/color"
      ],
      ar: [
        "الحرق الشديد التي تغطي >10% من سطح الجسم",
        "علامات العدوى (حمى، خطوط حمراء، صديد)",
        "رد فعل تحسسي شديد (تورم، صعوبة في التنفس)",
        "الآفات الجلدية المشبوهة التي تتغير في الحجم/اللون"
      ]
    },
    teachingMethod: {
      en: "Fortified wall analogy with built-in cooling/heating (sweat/blood vessels); demonstrate skin layers with models.",
      ar: "تشبيه الحائط المحصن مع تبريد/تدفئة مدمجة (عرق/أوعية دموية)؛ أظهر طبقات الجلد باستخدام النماذج."
    },
    analogy: {
      en: "A fortified wall with built-in climate control, security sensors, and repair mechanisms.",
      ar: "حائط محصن مع تحكم مناخي مدمج، وأجهزة استشعار أمان، وآليات إصلاح."
    },
    quickQuestions: {
      en: [
        "What are the three layers of the skin?",
        "How does sweating help regulate body temperature?",
        "Differentiate between first, second, and third-degree burns."
      ],
      ar: [
        "ما هي الطبقات الثلاث للجلد؟",
        "كيف يساعد التعرق في تنظيم درجة حرارة الجسم؟",
        "ما الفرق بين الحروق من الدرجة الأولى والثانية والثالثة؟"
      ]
    }
  },
  {
    id: "hematologic",
    name: {
      en: "Hematologic System",
      ar: "الجهاز الدموي"
    },
    definition: {
      en: "The system responsible for producing blood cells, transporting oxygen and nutrients, and defending against infection through immune responses.",
      ar: "النظام المسؤول عن إنتاج خلايا الدم، ونقل الأكسجين والمواد الغذائية، والدفاع ضد العدوى من خلال الاستجابات المناعية."
    },
    mainOrgans: {
      en: [
        "Bone marrow",
        "Spleen",
        "Liver",
        "Lymph nodes",
        "Blood vessels"
      ],
      ar: [
        "نخاع العظم",
        "الطحال",
        "الكبد",
        "العقد اللمفاوية",
        "الأوعية الدموية"
      ]
    },
    structureAndFunction: {
      en: "The hematologic system consists of blood components (red blood cells, white blood cells, platelets, plasma) and organs that produce them. It transports oxygen, nutrients, and waste, and provides immune defense.",
      ar: "يتكون الجهاز الدموي من مكونات الدم (خلايا الدم الحمراء، خلايا الدم البيضاء، الصفائح الدموية، البلازما) والأعضاء التي تنتجها. ينقل الأكسجين، والمواد الغذائية، والنفايات، ويوفر الدفاع المناعي."
    },
    mechanisms: {
      en: "Blood cell production in bone marrow → circulation → oxygen/nutrient delivery → waste removal → immune response",
      ar: "إنتاج خلايا الدم في نخاع العظم → الدورة → توصيل الأكسجين/المواد الغذائية → إزالة النفايات → الاستجابة المناعية"
    },
    keyMeasurements: {
      en: [
        "Red blood cell count: 4.2–5.9 million/μL (men), 3.8–5.2 million/μL (women)",
        "Hemoglobin: 13.5–17.5 g/dL (men), 12.0–15.5 g/dL (women)",
        "Hematocrit: 40–50% (men), 36–44% (women)",
        "White blood cell count: 4,000–11,000/μL",
        "Platelet count: 150,000–450,000/μL"
      ],
      ar: [
        "عدد خلايا الدم الحمراء: 4.2–5.9 مليون/μL (رجال)، 3.8–5.2 مليون/μL (نساء)",
        "الهيموغلوبين: 13.5–17.5 جم/دل (رجال)، 12.0–15.5 جم/دل (نساء)",
        "الهيماتوكريت: 40–50% (رجال)، 36–44% (نساء)",
        "عدد خلايا الدم البيضاء: 4,000–11,000/μL",
        "عدد الصفائح الدموية: 150,000–450,000/μL"
      ]
    },
    commonTests: {
      en: [
        "Complete blood count (CBC)",
        "Blood smear",
        "Coagulation factors (PT, PTT, INR)",
        "Iron studies (ferritin, transferrin)",
        "Vitamin B12 and folate levels",
        "Reticulocyte count"
      ],
      ar: [
        "عد خلايا الدم الكامل (CBC)",
        "مسحة الدم",
        "عوامل التخثر (PT، PTT، INR)",
        "دراسات الحديد (الفيريتين، الناقل)",
        "مستويات فيتامين B12 والحمض الفوليك",
        "عدد الخلايا الشبكية"
      ]
    },
    commonDisorders: {
      en: [
        "Anemia (iron deficiency, B12 deficiency)",
        "Leukemia",
        "Lymphoma",
        "Hemophilia",
        "Thrombocytopenia",
        "Sickle cell disease"
      ],
      ar: [
        "فقر الدم (نقص الحديد، نقص B12)",
        "اللوكيميا",
        "الليمفوما",
        "الهيموفيليا",
        "نقص الصفائح الدموية",
        "مرض الخلايا المنجلية"
      ]
    },
    emergencySigns: {
      en: [
        "Severe bleeding that won't stop",
        "Signs of severe anemia (shortness of breath, dizziness, pallor)",
        "Fever with low white blood cell count",
        "Easy bruising or petechiae",
        "Severe fatigue and weakness"
      ],
      ar: [
        "نزيف شديد لا يتوقف",
        "علامات فقر الدم الشديد (ضيق تنفس، دوخة، شحوب)",
        "حمى مع عدد خلايا الدم البيضاء منخفض",
        "كدمات سهلة أو بقع دموية صغيرة",
        "تعب وضعف شديد"
      ]
    },
    teachingMethod: {
      en: "Transport fleet + police + road repair crew analogy; demonstrate with blood cell models.",
      ar: "تشبيه أسطول النقل + الشرطة + طاقم إصلاح الطرق؛ أظهر باستخدام نماذج خلايا الدم."
    },
    analogy: {
      en: "A transport fleet with police and road repair crews ensuring smooth delivery and security.",
      ar: "أسطول نقل مع شرطة وطواقم إصلاح طرق تضمن التوصيل السلس والأمان."
    },
    quickQuestions: {
      en: [
        "Differentiate between anemia and polycythemia.",
        "What is the role of platelets in blood clotting?",
        "What are the different types of white blood cells and their functions?"
      ],
      ar: [
        "ما الفرق بين فقر الدم وفرط كريات الدم الحمراء؟",
        "ما دور الصفائح الدموية في تخثر الدم؟",
        "ما هي أنواع خلايا الدم البيضاء المختلفة ووظائفها؟"
      ]
    }
  },
  {
    id: "sensory",
    name: {
      en: "Sensory System",
      ar: "الجهاز الحسي"
    },
    definition: {
      en: "The system that detects and processes sensory information from the environment through specialized receptors and neural pathways.",
      ar: "النظام الذي يكتشف وي xửي معلومات حسية من البيئة من خلال مستقبلات متخصصة ومسارات عصبية."
    },
    mainOrgans: {
      en: [
        "Eyes (vision)",
        "Ears (hearing and balance)",
        "Nose (smell)",
        "Tongue (taste)",
        "Skin (touch, pressure, temperature, pain)"
      ],
      ar: [
        "العيون (الرؤية)",
        "الأذنين (السمع والتوازن)",
        "الأنف (الرائحة)",
        "اللسان (الطعوم)",
        "الجلد (اللمس، الضغط، درجة الحرارة، الألم)"
      ]
    },
    structureAndFunction: {
      en: "The sensory system consists of specialized sensory organs and receptors that detect physical and chemical stimuli from the environment and convert them into neural signals processed by the brain.",
      ar: "يتكون الجهاز الحسي من أعضاء حسية متخصصة ومستقبلات تكتشف المحفزات الفيزيائية والكيميائية من البيئة وتحولها إلى إشارات عصبية يعالجها الدماغ."
    },
    mechanisms: {
      en: "Stimulus detection → receptor activation → signal transduction → neural transmission → brain processing → perception",
      ar: "كشف المحفز → تنشيط المستقبل → تحويل الإشارة → نقل عصبي → معالجة الدماغ → الإدراك"
    },
    keyMeasurements: {
      en: [
        "Visual acuity: 20/20 (normal)",
        "Intraocular pressure: 10–21 mmHg",
        "Hearing threshold: 0–25 dB",
        "Taste sensitivity thresholds vary by substance",
        "Touch sensitivity: 2-point discrimination threshold"
      ],
      ar: [
        "حدة البصر: 20/20 (طبيعي)",
        "الضغط داخل العين: 10–21 مم زئبق",
        "عتبة السمع: 0–25 ديسيبل",
        "عتبات حساسية الطعم تختلف حسب المادة",
        "حساسية اللمس: عتبة التمييز بين نقطتين"
      ]
    },
    commonTests: {
      en: [
        "Visual acuity test",
        "Fundoscopy",
        "Audiometry",
        "Otoscopy",
        "Smell and taste tests",
        "Two-point discrimination test"
      ],
      ar: [
        "اختبار حدة البصر",
        "فحص قاع العين",
        "قياس السمع",
        "فحص الأذن",
        "اختبارات الرائحة والطعم",
        "اختبار التمييز بين نقطتين"
      ]
    },
    commonDisorders: {
      en: [
        "Cataracts",
        "Glaucoma",
        "Macular degeneration",
        "Hearing loss",
        "Tinnitus",
        "Anosmia (loss of smell)"
      ],
      ar: [
        "السل",
        "الزرق",
        "تعريض الصفار",
        "فقدان السمع",
        "طنين الأذن",
        "فقدان حاسة الشم (Anosmia)"
      ]
    },
    emergencySigns: {
      en: [
        "Sudden vision loss",
        "Severe eye pain with vision changes",
        "Sudden hearing loss",
        "Severe vertigo with nausea",
        "Loss of smell or taste"
      ],
      ar: [
        "فقدان البصر المفاجئ",
        "ألم عين شديد مع تغيرات في البصر",
        "فقدان السمع المفاجئ",
        "دوار شديد مع غثيان",
        "فقدان حاسة الشم أو الطعم"
      ]
    },
    teachingMethod: {
      en: "Energy converters directly linked to the brain analogy; demonstrate with sensory organ models.",
      ar: "تشبيه محولات الطاقة المرتبطة مباشرة بالدماغ؛ أظهر باستخدام نماذج الأعضاء الحسية."
    },
    analogy: {
      en: "Energy converters that transform environmental stimuli into neural signals for the brain to interpret.",
      ar: "محولات طاقة تحول المحفزات البيئية إلى إشارات عصبية ليقوم الدماغ بتفسيرها."
    },
    quickQuestions: {
      en: [
        "How do rods and cones in the eye differ in function?",
        "What is the pathway of sound waves to the brain?",
        "Differentiate between sensory and motor pathways."
      ],
      ar: [
        "كيف تختلف العصي والمخاريط في العين في الوظيفة؟",
        "ما مسار موجات الصوت إلى الدماغ؟",
        "ما الفرق بين المسارات الحسية والحركية؟"
      ]
    }
  },
  {
    id: "reproductive",
    name: {
      en: "Reproductive System",
      ar: "الجهاز التناسلي"
    },
    definition: {
      en: "The system responsible for producing gametes, hormones, and facilitating reproduction and child development.",
      ar: "النظام المسؤول عن إنتاج الgametes، والهرمونات، وتسهيل التكاثر وتطور الطفل."
    },
    mainOrgans: {
      en: [
        "Testes (in males)",
        "Epididymis",
        "Vas deferens",
        "Seminal vesicles",
        "Prostate gland",
        "Penis",
        "Ovaries (in females)",
        "Fallopian tubes",
        "Uterus",
        "Cervix",
        "Vagina",
        "Breasts"
      ],
      ar: [
        "الخصيتين (في الذكور)",
        "البربخ",
        "قناتي الناقل",
        "الحويصلات المنوية",
        "الغدة البروستاتية",
        "القضيب",
        "المبايض (في الإناث)",
        "قناتي فالوب",
        "الرحم",
        "العنق",
        "المهبل",
        "الثديين"
      ]
    },
    structureAndFunction: {
      en: "The reproductive system produces gametes (sperm and eggs), sex hormones, and facilitates fertilization, pregnancy, and child development. It differs significantly between males and females.",
      ar: "ينتج الجهاز التناسلي gametes (الحيوانات المنوية والبيضات)، والهرمونات الجنسية، ويسهل الإخصاب، والحمل، وتطور الطفل. يختلف بشكل كبير بين الذكور والإناث."
    },
    mechanisms: {
      en: "Hormonal regulation → gamete production → fertilization → embryonic development → birth",
      ar: "التنظيم الهرموني → إنتاج gametes → الإخصاب → تطور الجنين → الولادة"
    },
    keyMeasurements: {
      en: [
        "Testosterone: 300–1,000 ng/dL (men)",
        "Estrogen: 15–350 pg/mL (women, varies with cycle)",
        "Progesterone: 1–20 ng/mL (women, varies with cycle)",
        "FSH: 1.5–12.4 mIU/mL",
        "LH: 1.7–8.6 mIU/mL",
        "Sperm count: 15 million/mL or more"
      ],
      ar: [
        "التيستوستيرون: 300–1,000 نانوجرام/دل (رجال)",
        "الإيستروجين: 15–350 بيكتوغرام/مل (نساء، يختلف مع الدورة)",
        "البروجستيرون: 1–20 نانوجرام/مل (نساء، يختلف مع الدورة)",
        "FSH: 1.5–12.4 mIU/mL",
        "LH: 1.7–8.6 mIU/mL",
        "عدد الحيوانات المنوية: 15 مليون/مل أو أكثر"
      ]
    },
    commonTests: {
      en: [
        "Hormone levels (FSH, LH, estrogen, progesterone, testosterone)",
        "Semen analysis",
        "Pap smear",
        "Pelvic ultrasound",
        "Breast imaging (mammography, ultrasound)",
        "Pregnancy tests (hCG)"
      ],
      ar: [
        "مستويات الهرمونات (FSH، LH، الإيستروجين، البروجستيرون، التيستوستيرون)",
        "تحليل السائل المنوي",
        "مسحة عنق الرحم",
        "المسح بالموجات فوق الصوتية للحوض",
        "تصوير الثدي (التصوير الشعاعي، الموجات فوق الصوتية)",
        "اختبارات الحمل (hCG)"
      ]
    },
    commonDisorders: {
      en: [
        "Menstrual disorders",
        "Polycystic ovary syndrome (PCOS)",
        "Endometriosis",
        "Benign prostatic hyperplasia (BPH)",
        "Erectile dysfunction",
        "Infertility"
      ],
      ar: [
        "اضطرابات الحيض",
        "متلازمة تكيس المبيض (PCOS)",
        "إنتاميوزيس",
        "تكيس الغدة البروستاتية الحميد (BPH)",
        "ضعف الانتصاب",
        "العقم"
      ]
    },
    emergencySigns: {
      en: [
        "Severe pelvic pain",
        "Heavy vaginal bleeding",
        "Testicular pain or swelling",
        "Signs of ectopic pregnancy (abdominal pain, vaginal bleeding)",
        "Severe pain during urination"
      ],
      ar: [
        "ألم حوضي شديد",
        "نزيف مهبلي غزير",
        "ألم أو تورم في الخصية",
        "علامات الحمل خارج الرحم (ألم بطني، نزيف مهبلي)",
        "ألم شديد أثناء التبول"
      ]
    },
    teachingMethod: {
      en: "Life production line under precise hormonal control analogy; demonstrate with reproductive organ models.",
      ar: "تشبيه خط إنتاج الحياة تحت تحكم هرموني دقيق؛ أظهر باستخدام نماذج الأعضاء التناسلية."
    },
    analogy: {
      en: "A life production line with precise hormonal orchestration for creating new life.",
      ar: "خط إنتاج الحياة مع تناغم هرموني دقيق لإنشاء حياة جديدة."
    },
    quickQuestions: {
      en: [
        "Differentiate between male and female reproductive anatomy.",
        "What is the menstrual cycle and its phases?",
        "How does fertilization occur?"
      ],
      ar: [
        "ما الفرق بين تشريح الجهاز التناسلي الذكري والأنثوي؟",
        "ما هي الدورة الشهرية ومراحلها؟",
        "كيف يحدث الإخصاب؟"
      ]
    }
  }
];