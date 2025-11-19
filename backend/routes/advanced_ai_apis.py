"""
Advanced AI APIs
Endpoints for MONAI, BioBERT, DeepVariant, and nnU-Net
"""

from fastapi import APIRouter, File, UploadFile, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import numpy as np
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/advanced-ai", tags=["Advanced AI"])


# ==================== MONAI Endpoints ====================

class MONAISegmentationRequest(BaseModel):
    image_data: List[List[List[float]]]  # 3D image
    model_type: str = "unet"
    preprocessing: bool = True


@router.post("/monai/segment")
async def monai_segment_image(request: MONAISegmentationRequest):
    """
    Perform medical image segmentation using MONAI
    """
    try:
        from ..ai_models.advanced import monai_wrapper
        
        # Convert to numpy array
        image = np.array(request.image_data)
        
        # Perform segmentation
        result = monai_wrapper.segment_medical_image(
            image=image,
            preprocessing=request.preprocessing
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Error in MONAI segmentation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/monai/train")
async def monai_train_model(
    num_epochs: int = 100,
    learning_rate: float = 0.0001
):
    """
    Train MONAI segmentation model
    """
    try:
        from ..ai_models.advanced import monai_wrapper
        
        # In production, load actual training data
        train_data = []  # Placeholder
        val_data = []  # Placeholder
        
        result = monai_wrapper.train_model(
            train_data=train_data,
            val_data=val_data,
            num_epochs=num_epochs,
            learning_rate=learning_rate
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Error in MONAI training: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== BioBERT Endpoints ====================

class BioBERTNERRequest(BaseModel):
    text: str


class BioBERTQARequest(BaseModel):
    question: str
    context: str


class BioBERTClassificationRequest(BaseModel):
    text: str


@router.post("/biobert/extract-entities")
async def biobert_extract_entities(request: BioBERTNERRequest):
    """
    Extract biomedical entities from clinical text
    """
    try:
        from ..ai_models.advanced import biobert_wrapper
        
        result = biobert_wrapper.extract_biomedical_entities(request.text)
        return result
        
    except Exception as e:
        logger.error(f"Error in BioBERT NER: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/biobert/answer-question")
async def biobert_answer_question(request: BioBERTQARequest):
    """
    Answer medical questions using BioBERT
    """
    try:
        from ..ai_models.advanced import biobert_wrapper
        
        result = biobert_wrapper.answer_medical_question(
            question=request.question,
            context=request.context
        )
        return result
        
    except Exception as e:
        logger.error(f"Error in BioBERT QA: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/biobert/classify-text")
async def biobert_classify_text(request: BioBERTClassificationRequest):
    """
    Classify medical text into categories
    """
    try:
        from ..ai_models.advanced import biobert_wrapper
        
        result = biobert_wrapper.classify_medical_text(request.text)
        return result
        
    except Exception as e:
        logger.error(f"Error in BioBERT classification: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== DeepVariant Endpoints ====================

class DeepVariantCallRequest(BaseModel):
    bam_file: str
    ref_genome: str
    output_vcf: str
    regions: Optional[str] = None


class DeepVariantAnnotateRequest(BaseModel):
    vcf_file: str
    annotation_db: str = "clinvar"


class DeepVariantReportRequest(BaseModel):
    vcf_file: str
    patient_id: str


@router.post("/deepvariant/call-variants")
async def deepvariant_call_variants(request: DeepVariantCallRequest):
    """
    Call genetic variants using DeepVariant
    """
    try:
        from ..ai_models.advanced import deepvariant_wrapper
        
        result = deepvariant_wrapper.call_variants(
            bam_file=request.bam_file,
            ref_genome=request.ref_genome,
            output_vcf=request.output_vcf,
            regions=request.regions
        )
        return result
        
    except Exception as e:
        logger.error(f"Error in DeepVariant variant calling: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/deepvariant/annotate-variants")
async def deepvariant_annotate_variants(request: DeepVariantAnnotateRequest):
    """
    Annotate genetic variants with clinical significance
    """
    try:
        from ..ai_models.advanced import deepvariant_wrapper
        
        result = deepvariant_wrapper.annotate_variants(
            vcf_file=request.vcf_file,
            annotation_db=request.annotation_db
        )
        return result
        
    except Exception as e:
        logger.error(f"Error in variant annotation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/deepvariant/generate-report")
async def deepvariant_generate_report(request: DeepVariantReportRequest):
    """
    Generate genomic analysis report
    """
    try:
        from ..ai_models.advanced import deepvariant_wrapper
        
        result = deepvariant_wrapper.generate_report(
            vcf_file=request.vcf_file,
            patient_id=request.patient_id
        )
        return result
        
    except Exception as e:
        logger.error(f"Error generating genomic report: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== nnU-Net Endpoints ====================

class nnUNetPrepareRequest(BaseModel):
    images: List[str]
    labels: List[str]
    dataset_name: str = "Medical"


class nnUNetTrainRequest(BaseModel):
    configuration: str = "3d_fullres"
    fold: int = 0
    num_epochs: int = 1000


class nnUNetPredictRequest(BaseModel):
    input_folder: str
    output_folder: str
    configuration: str = "3d_fullres"
    folds: Optional[List[int]] = None


class nnUNetEvaluateRequest(BaseModel):
    predictions_folder: str
    ground_truth_folder: str


@router.post("/nnunet/prepare-dataset")
async def nnunet_prepare_dataset(request: nnUNetPrepareRequest):
    """
    Prepare dataset in nnU-Net format
    """
    try:
        from ..ai_models.advanced import nnunet_wrapper
        
        result = nnunet_wrapper.prepare_dataset(
            images=request.images,
            labels=request.labels,
            dataset_name=request.dataset_name
        )
        return result
        
    except Exception as e:
        logger.error(f"Error preparing nnU-Net dataset: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/nnunet/plan-preprocess")
async def nnunet_plan_preprocess():
    """
    Run nnU-Net planning and preprocessing
    """
    try:
        from ..ai_models.advanced import nnunet_wrapper
        
        result = nnunet_wrapper.plan_and_preprocess()
        return result
        
    except Exception as e:
        logger.error(f"Error in nnU-Net planning: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/nnunet/train")
async def nnunet_train(request: nnUNetTrainRequest):
    """
    Train nnU-Net model
    """
    try:
        from ..ai_models.advanced import nnunet_wrapper
        
        result = nnunet_wrapper.train(
            configuration=request.configuration,
            fold=request.fold,
            num_epochs=request.num_epochs
        )
        return result
        
    except Exception as e:
        logger.error(f"Error in nnU-Net training: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/nnunet/predict")
async def nnunet_predict(request: nnUNetPredictRequest):
    """
    Run nnU-Net inference
    """
    try:
        from ..ai_models.advanced import nnunet_wrapper
        
        result = nnunet_wrapper.predict(
            input_folder=request.input_folder,
            output_folder=request.output_folder,
            configuration=request.configuration,
            folds=request.folds
        )
        return result
        
    except Exception as e:
        logger.error(f"Error in nnU-Net prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/nnunet/evaluate")
async def nnunet_evaluate(request: nnUNetEvaluateRequest):
    """
    Evaluate nnU-Net segmentation results
    """
    try:
        from ..ai_models.advanced import nnunet_wrapper
        
        result = nnunet_wrapper.evaluate(
            predictions_folder=request.predictions_folder,
            ground_truth_folder=request.ground_truth_folder
        )
        return result
        
    except Exception as e:
        logger.error(f"Error in nnU-Net evaluation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/nnunet/best-configuration")
async def nnunet_best_configuration():
    """
    Find best nnU-Net configuration
    """
    try:
        from ..ai_models.advanced import nnunet_wrapper
        
        result = nnunet_wrapper.find_best_configuration()
        return result
        
    except Exception as e:
        logger.error(f"Error finding best configuration: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Combined Analysis Endpoint ====================

class CombinedAnalysisRequest(BaseModel):
    patient_id: str
    medical_image: Optional[List[List[List[float]]]] = None
    clinical_text: Optional[str] = None
    genomic_vcf: Optional[str] = None


@router.post("/combined-analysis")
async def combined_advanced_analysis(request: CombinedAnalysisRequest):
    """
    Perform combined analysis using multiple advanced AI models
    """
    try:
        results = {
            'patient_id': request.patient_id,
            'analyses': {}
        }
        
        # MONAI analysis if image provided
        if request.medical_image:
            from ..ai_models.advanced import monai_wrapper
            image = np.array(request.medical_image)
            results['analyses']['imaging'] = monai_wrapper.segment_medical_image(image)
        
        # BioBERT analysis if text provided
        if request.clinical_text:
            from ..ai_models.advanced import biobert_wrapper
            results['analyses']['clinical_text'] = biobert_wrapper.extract_biomedical_entities(request.clinical_text)
        
        # DeepVariant analysis if genomic data provided
        if request.genomic_vcf:
            from ..ai_models.advanced import deepvariant_wrapper
            results['analyses']['genomics'] = deepvariant_wrapper.generate_report(
                vcf_file=request.genomic_vcf,
                patient_id=request.patient_id
            )
        
        results['success'] = True
        results['message'] = 'Combined analysis completed'
        
        return results
        
    except Exception as e:
        logger.error(f"Error in combined analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))
