// Medical Reference Data - Body Systems and AI Analysis Algorithms
export const medicalReferenceData = {
  bodySystems: [
    {
      id: 'nervous',
      name: 'Nervous System',
      description: 'Controls cognition, memory, motor function, and autonomic regulation',
      mainOrgans: [
        { name: 'Brain', weight: '≈1.3–1.5 kg', percentage: '≈ 2% of body weight' },
        { name: 'Spinal Cord', weight: '≈35–45 g', percentage: '' },
        { name: 'Peripheral Nerves', weight: '', percentage: '' }
      ],
      systemDistribution: 'Brain ≈ 95% of total nervous mass; spinal cord and nerves ≈ 5%',
      functions: ['Cognition', 'Memory', 'Motor control', 'Autonomic regulation'],
      commonTests: ['MRI/CT of brain and spine', 'EEG', 'Cognitive assessments'],
      keyDiseases: ['Stroke', 'Tumors', 'Multiple sclerosis', 'Epilepsy', 'Dementia']
    },
    {
      id: 'cardiovascular',
      name: 'Cardiovascular System',
      description: 'Responsible for blood circulation and cardiac function',
      mainOrgans: [
        { name: 'Heart', weight: '≈250–350 g', percentage: '0.4–0.5% of body weight' },
        { name: 'Arteries', weight: '', percentage: '' },
        { name: 'Veins', weight: '', percentage: '' },
        { name: 'Capillaries', weight: '', percentage: '' }
      ],
      systemDistribution: 'Blood is the largest component, followed by vessel walls and heart',
      bloodVolume: '≈ 7–8% of weight (≈ 5–6 L)',
      commonTests: ['ECG', 'Echocardiography', 'Doppler', 'CT-Angiography', 'Troponin/BNP assays'],
      keyDiseases: ['Coronary artery disease', 'Heart failure', 'Arrhythmias', 'Strokes']
    },
    {
      id: 'respiratory',
      name: 'Respiratory System',
      description: 'Facilitates gas exchange and breathing',
      mainOrgans: [
        { name: 'Nose', weight: '', percentage: '' },
        { name: 'Pharynx', weight: '', percentage: '' },
        { name: 'Larynx', weight: '', percentage: '' },
        { name: 'Trachea', weight: '', percentage: '' },
        { name: 'Lungs', weight: '≈1–1.3 kg', percentage: '≈ 1.5–2%' }
      ],
      systemDistribution: 'Lungs > tracheobronchial tree > upper airways',
      commonTests: ['Chest X-ray/CT', 'Spirometry', 'Arterial blood gases'],
      keyDiseases: ['COPD', 'Asthma', 'Infections', 'Lung cancer', 'Pulmonary embolism']
    },
    {
      id: 'digestive',
      name: 'Digestive System',
      description: 'Processes food and absorbs nutrients',
      mainOrgans: [
        { name: 'Mouth', weight: '', percentage: '' },
        { name: 'Esophagus', weight: '', percentage: '' },
        { name: 'Stomach', weight: '', percentage: '' },
        { name: 'Intestines', weight: '', percentage: '' },
        { name: 'Liver', weight: '≈ 1.4–1.8 kg', percentage: '' },
        { name: 'Gallbladder', weight: '', percentage: '' },
        { name: 'Pancreas', weight: '≈ 80–120 g', percentage: '' }
      ],
      systemDistribution: 'Liver ≈ 40–50% of total digestive mass, followed by intestines, stomach, pancreas, gallbladder',
      commonTests: ['Ultrasound/CT/MRI', 'Endoscopy', 'Liver/pancreatic enzymes', 'Absorption tests'],
      keyDiseases: ['Fatty liver', 'Cirrhosis', 'Pancreatitis', 'Ulcers', 'IBD', 'Cancers']
    },
    {
      id: 'muscular',
      name: 'Muscular System',
      description: 'Enables movement and maintains posture',
      mass: '≈ 40–50% of total body weight (≈ 30–35 kg in a 70 kg male)',
      includes: ['Skeletal muscles', 'Smooth muscles', 'Cardiac muscles'],
      systemDistribution: 'Skeletal muscles dominate by mass',
      commonTests: ['Strength/function tests', 'CK enzymes', 'Muscular MRI', 'EMG'],
      keyDiseases: ['Muscular dystrophy', 'Atrophy', 'Myositis', 'Injuries']
    },
    {
      id: 'skeletal',
      name: 'Skeletal System',
      description: 'Provides structural support and protection',
      mainOrgans: [
        { name: 'Bones', weight: '≈ 10–12 kg', percentage: '≈ 15%' },
        { name: 'Cartilage', weight: '', percentage: '' },
        { name: 'Joints', weight: '', percentage: '' }
      ],
      systemDistribution: 'Cortical > trabecular bone; largest = femur, pelvis, spine',
      commonTests: ['X-ray/CT/MRI', 'DEXA (bone density)', 'Calcium/Vit D'],
      keyDiseases: ['Osteoporosis', 'Fractures', 'Arthritis', 'Bone tumors']
    },
    {
      id: 'urinary',
      name: 'Urinary (Excretory) System',
      description: 'Filters waste and regulates fluid balance',
      mainOrgans: [
        { name: 'Kidneys', weight: '≈ 120–170 g each', percentage: '' },
        { name: 'Ureters', weight: '', percentage: '' },
        { name: 'Bladder', weight: '', percentage: '' },
        { name: 'Urethra', weight: '', percentage: '' }
      ],
      systemDistribution: 'Kidneys = main functional mass',
      commonTests: ['Creatinine', 'Urea', 'Urinalysis', 'Ultrasound/CT-Urography'],
      keyDiseases: ['CKD', 'Stones', 'Infections', 'Obstructions']
    },
    {
      id: 'reproductive',
      name: 'Reproductive System',
      description: 'Enables reproduction and hormone production',
      maleOrgans: [
        { name: 'Testes', weight: '≈ 15–25 g each', percentage: '' },
        { name: 'Prostate', weight: '≈ 20–30 g', percentage: '' },
        { name: 'Penis', weight: '', percentage: '' }
      ],
      femaleOrgans: [
        { name: 'Ovaries', weight: '≈ 5–10 g each', percentage: '' },
        { name: 'Uterus', weight: '≈ 50–80 g variable', percentage: '' },
        { name: 'Vagina', weight: '', percentage: '' }
      ],
      commonTests: ['Ultrasound', 'Hormonal panels', 'Pap smear', 'PSA'],
      keyDiseases: ['Infertility', 'Tumors', 'Hormonal disorders', 'Infections']
    },
    {
      id: 'lymphatic',
      name: 'Lymphatic / Immune System',
      description: 'Defends against pathogens and maintains fluid balance',
      mainOrgans: [
        { name: 'Spleen', weight: '≈ 100–200 g', percentage: '' },
        { name: 'Lymph Nodes', weight: '', percentage: '' },
        { name: 'Thymus', weight: 'Prominent in children', percentage: '' },
        { name: 'Bone Marrow', weight: '', percentage: '' }
      ],
      systemDistribution: 'Spleen + nodes + marrow = main masses',
      commonTests: ['CBC', 'Smear', 'Flow cytometry', 'Antibody/antigen assays'],
      keyDiseases: ['Lymphoma', 'Leukemia', 'Immunodeficiencies', 'Autoimmune disorders']
    },
    {
      id: 'endocrine',
      name: 'Endocrine (Hormonal) System',
      description: 'Regulates body functions through hormone secretion',
      mainOrgans: [
        { name: 'Pituitary', weight: '≈ 0.5–1 g', percentage: '' },
        { name: 'Thyroid', weight: '≈ 15–25 g', percentage: '' },
        { name: 'Adrenals', weight: '≈ 4–6 g each', percentage: '' },
        { name: 'Endocrine Pancreas', weight: '', percentage: '' },
        { name: 'Gonads', weight: '', percentage: '' }
      ],
      commonTests: ['Hormones (TSH/T4/T3, cortisol, etc.)', 'Functional imaging', 'Ultrasound'],
      keyDiseases: ['Hypo/Hyperthyroidism', 'Cushing\'s/Addison\'s', 'Diabetes']
    },
    {
      id: 'integumentary',
      name: 'Integumentary System',
      description: 'Provides protection and temperature regulation',
      mainOrgans: [
        { name: 'Skin', weight: '≈ 3–5 kg', percentage: '≈ 15–16%' },
        { name: 'Hair', weight: '', percentage: '' },
        { name: 'Nails', weight: '', percentage: '' },
        { name: 'Sweat/Sebaceous Glands', weight: '', percentage: '' }
      ],
      commonTests: ['Clinical exam', 'Dermoscopy', 'Biopsy', 'High-resolution imaging'],
      keyDiseases: ['Skin cancers', 'Psoriasis', 'Eczema', 'Infections']
    }
  ],
  medicalAI: {
    imaging: {
      name: 'Medical Imaging',
      domains: ['Radiology', 'Ultrasound', 'Endoscopy', 'Dermoscopy', 'Dental'],
      tasks: [
        'Classification',
        'Lesion detection',
        'Segmentation',
        'Growth tracking',
        'Registration',
        'Quantitative measurement',
        'Image enhancement'
      ],
      coreModels: {
        classification: ['ResNet', 'DenseNet', 'EfficientNet', 'ConvNeXt', 'ViT', 'Swin-Transformer'],
        detection: ['YOLO (v5/v8/v11)', 'Faster/Mask R-CNN', 'RetinaNet'],
        segmentation: ['U-Net', 'U-Net++', 'nnU-Net (strongest in medical)', 'DeepLab v3+'],
        '3dImaging': ['3D U-Net', 'V-Net', 'nnU-Net-3D'],
        registration: ['VoxelMorph (DL-based) + ANTs/ITK classical'],
        enhancement: [
          'DnCNN (denoising)',
          'ESRGAN/SwinIR (super-resolution)',
          'N2V/N2S'
        ],
        reconstruction: [
          'DL-CS',
          'UNet-Reconstruction for MRI/CT'
        ]
      },
      useCases: {
        'chestXrayCT': {
          condition: 'Nodule/pneumonia/effusion',
          models: 'YOLO + U-Net; ViT/Swin for classification'
        },
        'brainMRI': {
          condition: 'Tumor/stroke',
          models: '3D U-Net or nnU-Net; ViT-3D for grading'
        },
        'cardiacEcho': {
          condition: 'Chamber segmentation',
          models: 'U-Net + Regression; frame-wise tracking'
        },
        dermatology: {
          condition: 'Skin lesions',
          models: 'EfficientNet/ViT + Grad-CAM; U-Net for lesion masking'
        }
      },
      qualitySafety: {
        probabilityCalibration: ['Temperature scaling', 'Isotonic'],
        classImbalance: ['Focal Loss', 'Targeted augmentation'],
        uncertainty: ['Monte-Carlo Dropout', 'Deep Ensembles'],
        interpretability: ['Grad-CAM', 'Integrated Gradients', 'RISE']
      }
    },
    digitalPathology: {
      name: 'Digital Pathology',
      subtitle: '(Whole-Slide Images, WSI)',
      tasks: [
        'Pattern classification',
        'Tumor grading',
        'Cell counting',
        'Region labeling'
      ],
      models: [
        'MIL (CLAM, ABMIL) + ResNet/ViT/Swin backbones',
        'Hover-Net, U-Net++ (Cell/Nuclei Segmentation)',
        'Super-resolution + tile-wise inference (High-Resolution Handling)'
      ]
    },
    physiologicalSignals: {
      name: 'Physiological Signals',
      subtitle: '(ECG, EEG, PPG, SpO₂)',
      tasks: [
        'Arrhythmia/seizure detection',
        'Risk prediction'
      ],
      models: [
        '1D-CNN (InceptionTime)',
        'TCN (Temporal Conv Nets)',
        'LSTM/GRU',
        'Temporal Transformers (TST, TimesNet)'
      ],
      examples: {
        ecg: {
          conditions: 'Afib/VT/VF',
          models: '1D-CNN + Attention'
        },
        eeg: {
          conditions: 'Seizures/sleep stages',
          models: 'CNN-LSTM or Transformer'
        }
      },
      preprocessing: [
        'Filtering',
        'Windowing',
        'Motion artifact removal',
        'Masking'
      ]
    },
    laboratoryData: {
      name: 'Laboratory & Tabular EHR Data',
      tasks: [
        'Risk prediction',
        'Early warning (Sepsis/AKI)',
        'Treatment recommendation'
      ],
      models: {
        tabularBoosters: [
          'XGBoost',
          'LightGBM',
          'CatBoost'
        ],
        traditional: [
          'Calibrated logistic regression'
        ],
        neuralNetworks: [
          'TabNet',
          'FT-Transformer (for large datasets)'
        ],
        temporal: [
          'TFT',
          'N-BEATS',
          'TCN'
        ]
      },
      bestPractices: [
        'Missing-value imputation (MICE)',
        'Calibration',
        'SHAP/LIME for explainability',
        'Group-aware CV to avoid data leakage'
      ]
    },
    medicalText: {
      name: 'Medical Text',
      subtitle: '(NLP for Reports, Notes, Prescriptions)',
      tasks: [
        'Named Entity Recognition',
        'ICD/LOINC coding',
        'Report summarization',
        'Knowledge retrieval',
        'Clinical QA'
      ],
      models: [
        'BioBERT',
        'ClinicalBERT',
        'PubMedBERT',
        'BioMegatron',
        'Longformer/BigBird (for long texts)',
        'DeBERTa-v3'
      ],
      summarization: [
        'T5',
        'BART'
      ],
      rag: 'Retrieval-Augmented Generation (RAG): medical embeddings + specialized indices + policy context',
      compliance: [
        'De-identification',
        'UMLS/SNOMED terminology mapping',
        'Factual validation'
      ]
    },
    genomicsProteomics: {
      name: 'Genomics & Proteomics',
      tasks: [
        'Variant classification (pathogenic/benign)',
        'Drug response prediction',
        'Multi-omics integration'
      ],
      models: [
        'Graph Neural Networks',
        'DNABERT (sequence transformers)',
        'Regularized tabular nets',
        'Late/Intermediate Fusion architectures'
      ]
    },
    multimodalFusion: {
      name: 'Multimodal Fusion',
      subtitle: '(Images + Text + Labs + Records)',
      fusionStrategies: {
        early: 'Joint embedding space (difficult to train)',
        intermediate: 'Specialized branches (CNN/ViT, BERT, GBDT/MLP) merged via attention',
        late: 'Combine probabilities/votes with calibration – most robust in production'
      },
      models: [
        'Cross-Attention',
        'Perceiver IO',
        'Multimodal Transformers'
      ]
    },
    causalLearning: {
      name: 'Causal Learning & Therapeutic Decision',
      causality: [
        'Propensity Score Matching/Weighting',
        'Causal Forests',
        'DoWhy/DAG models'
      ],
      treatmentOptimization: [
        'Reinforcement Learning (RL) with safety constraints',
        'Clinical simulators'
      ]
    },
    privacyGovernance: {
      name: 'Privacy & Governance',
      techniques: [
        {
          name: 'Federated Learning (FL)',
          description: 'Decentralized training across hospitals'
        },
        {
          name: 'Differential Privacy (DP)',
          description: 'Statistical noise protection during training'
        },
        {
          name: 'Encryption',
          description: 'Field-level and TLS secure channels'
        },
        {
          name: 'Auditing',
          description: 'Model/Dataset cards, traceable logs for clinical compliance'
        }
      ]
    },
    qualityValidation: {
      name: 'Quality & Clinical Validation',
      metrics: [
        'Dice/IoU (segmentation)',
        'mAP (detection)',
        'AUROC/AUPRC',
        'Sensitivity/Specificity',
        'Calibration Curve/Brier score'
      ],
      externalValidation: 'Multi-center testing to avoid local bias',
      postDeployment: [
        'Detect drift (data/label/concept)',
        'Alert systems',
        'Periodic recalibration'
      ]
    },
    implementationPipelines: {
      name: 'Practical Implementation Pipelines',
      pipelines: [
        {
          name: 'IMAGING PIPELINE',
          steps: [
            'DICOM → Normalization/Cropping/Registration',
            'Models (YOLO + U-Net/nnU-Net + ViT)',
            'Calibration',
            'Structured Report (FHIR/HL7) + Interpretability Maps (Grad-CAM)'
          ]
        },
        {
          name: 'ECG/EEG PIPELINE',
          steps: [
            'Filtering/Segmentation',
            '1D-CNN/TCN/Transformer',
            'Calibrated probabilities + temporal saliency maps'
          ]
        },
        {
          name: 'LAB & EHR PIPELINE',
          steps: [
            'Feature engineering + time-windows',
            'LightGBM/XGBoost',
            'SHAP explanations',
            'Risk alerts'
          ]
        },
        {
          name: 'NLP PIPELINE',
          steps: [
            'Normalization',
            'Bio/ClinicalBERT (NER/ICD/T5 summarization)',
            'RAG for guideline retrieval'
          ]
        },
        {
          name: 'MULTIMODAL PIPELINE',
          steps: [
            'Specialized branches + Intermediate/Late Fusion',
            'Quality control + Calibration'
          ]
        }
      ]
    },
    suggestedModules: [
      {
        name: 'Chest Module',
        description: 'X-ray/CT analysis for pulmonary conditions',
        implementation: 'X-ray/CT (YOLO + U-Net) → automated reporting + calibrated probabilities'
      },
      {
        name: 'Brain Module',
        description: 'MRI analysis for neurological conditions',
        implementation: '3D MRI (nnU-Net) for stroke/tumor segmentation + measurement lines'
      },
      {
        name: 'Cardiac Module',
        description: 'ECG and echocardiography analysis',
        implementation: 'ECG (1D-CNN/Transformer) + Echo segmentation'
      },
      {
        name: 'Lab Module',
        description: 'Early risk prediction from laboratory data',
        implementation: 'LightGBM for early risk prediction (Sepsis/AKI) + alerts'
      },
      {
        name: 'NLP Module',
        description: 'Medical text processing and clinical decision support',
        implementation: 'ICD/LOINC coding + report summarization + RAG for clinical guidelines'
      },
      {
        name: 'Fusion Module',
        description: 'Meta-service combining multiple AI outputs',
        implementation: 'Meta-service combining outputs into a reasoned, explainable clinical decision'
      }
    ]
  }
};