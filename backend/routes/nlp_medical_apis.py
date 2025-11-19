"""
Complete Medical NLP APIs
Comprehensive endpoints for medical text analysis, summarization, and classification
"""

from fastapi import APIRouter, HTTPException, Depends, Body
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime

from ai_models.nlp_medical import ComprehensiveMedicalTextAnalyzer

router = APIRouter(prefix="/api/nlp", tags=["Medical NLP"])

# Global analyzer instance
text_analyzer = None

def get_text_analyzer():
    global text_analyzer
    if text_analyzer is None:
        text_analyzer = ComprehensiveMedicalTextAnalyzer()
    return text_analyzer


# ==================== REQUEST MODELS ====================

class MedicalTextData(BaseModel):
    """Medical text for analysis"""
    text: str = Field(..., min_length=50, description="The medical text to be analyzed (e.g., clinical note, discharge summary)")
    report_type: Optional[str] = Field("clinical_note", description="Type of the medical report")
    patient_id: Optional[int] = None

    class Config:
        schema_extra = {
            "example": {
                "text": "Patient presents with a 2-day history of fever, cough, and shortness of breath. Chest X-ray shows bilateral infiltrates consistent with pneumonia. Plan: Start Amoxicillin 500mg three times daily.",
                "report_type": "emergency_department_note",
                "patient_id": 12345
            }
        }

class QuestionAnsweringRequest(BaseModel):
    """Request for answering a question based on a medical text"""
    context: str = Field(..., description="The medical text providing context")
    question: str = Field(..., description="The question to be answered")

class TextComparisonRequest(BaseModel):
    """Request for comparing two medical texts"""
    text1: str
    text2: str
    comparison_type: str = Field("similarity", description="Type of comparison (similarity, difference)")


# ==================== CORE ANALYSIS ENDPOINTS ====================

@router.post("/analyze-report")
async def analyze_medical_report(
    text_data: MedicalTextData,
    analyzer: ComprehensiveMedicalTextAnalyzer = Depends(get_text_analyzer)
):
    """
    Comprehensive analysis of a medical report or clinical note.

    **Features:**
    - **Summarization:** Generates a concise summary of the report.
    - **Specialty Classification:** Classifies the text into a medical specialty (e.g., Cardiology, Neurology).
    - **Diagnosis Extraction:** Identifies the primary diagnosis and any other mentioned diagnoses.
    - **Named Entity Recognition (NER):** Extracts key entities:
        - Diseases
        - Medications
        - Symptoms
        - Procedures
        - Lab Tests
        - Vital Signs
    - **Treatment Plan Extraction:** Identifies the recommended treatment plan, including medications and dosages.

    **Returns:**
    A detailed JSON object containing the full analysis.
    """
    try:
        # Analyze the text
        results = analyzer.analyze(text_data.text)

        # Add metadata
        if text_data.patient_id:
            results['patient_id'] = text_data.patient_id
        results['report_type'] = text_data.report_type
        results['analysis_timestamp'] = datetime.now().isoformat()

        return JSONResponse(content={
            'success': True,
            'analysis': results,
            'message': 'Medical text analysis completed successfully'
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/batch-analyze-reports")
async def batch_analyze_medical_reports(
    reports: List[MedicalTextData],
    analyzer: ComprehensiveMedicalTextAnalyzer = Depends(get_text_analyzer)
):
    """
    Batch analysis of multiple medical reports.

    **Parameters:**
    - reports: A list of medical text data objects.

    **Returns:**
    - A list of analysis results for each report.
    - Success and failure counts.
    """
    results = []
    failed_count = 0

    for idx, report_data in enumerate(reports):
        try:
            analysis = analyzer.analyze(report_data.text)
            analysis['patient_id'] = report_data.patient_id
            analysis['report_type'] = report_data.report_type

            results.append({
                'index': idx,
                'status': 'success',
                'analysis': analysis
            })
        except Exception as e:
            failed_count += 1
            results.append({
                'index': idx,
                'status': 'failed',
                'error': str(e)
            })

    return JSONResponse(content={
        'success': True,
        'results': results,
        'total_analyzed': len(reports),
        'failed_count': failed_count,
        'message': f'Batch analysis completed: {len(reports) - failed_count}/{len(reports)} successful'
    })


# ==================== SPECIFIC FEATURE ENDPOINTS ====================

@router.post("/extract-entities")
async def extract_medical_entities(
    text_data: MedicalTextData,
    analyzer: ComprehensiveMedicalTextAnalyzer = Depends(get_text_analyzer)
):
    """
    Extract named entities (diseases, drugs, symptoms, etc.) from a medical text.
    """
    try:
        entities = analyzer.ner_extractor.extract_entities(text_data.text)
        return JSONResponse(content={
            'success': True,
            'entities': entities,
            'message': 'Entity extraction completed successfully'
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Extraction failed: {str(e)}")


@router.post("/summarize")
async def summarize_medical_text(
    text_data: MedicalTextData,
    analyzer: ComprehensiveMedicalTextAnalyzer = Depends(get_text_analyzer)
):
    """
    Generate a summary of a medical report.
    """
    try:
        summary = analyzer.summarizer.summarize(text_data.text)
        return JSONResponse(content={
            'success': True,
            'summary': summary,
            'original_length': len(text_data.text),
            'summary_length': len(summary),
            'message': 'Summarization completed successfully'
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summarization failed: {str(e)}")


@router.post("/classify-specialty")
async def classify_medical_specialty(
    text_data: MedicalTextData,
    analyzer: ComprehensiveMedicalTextAnalyzer = Depends(get_text_analyzer)
):
    """
    Classify a medical text into its corresponding medical specialty.
    """
    try:
        classification = analyzer.classifier.classify(text_data.text)
        return JSONResponse(content={
            'success': True,
            'classification': classification,
            'message': 'Classification completed successfully'
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Classification failed: {str(e)}")


# ==================== ADVANCED NLP ENDPOINTS ====================

@router.post("/question-answering")
async def answer_medical_question(
    qa_request: QuestionAnsweringRequest
):
    """
    Answer a question based on a provided medical text.
    (This is a placeholder and would require a dedicated QA model in production)
    """
    try:
        # Placeholder logic
        question_lower = qa_request.question.lower()
        context_lower = qa_request.context.lower()
        answer = "Answer not found in the provided text."
        confidence = 0.1

        if "what is the diagnosis" in question_lower:
            match = re.search(r'diagnosis[:\s]+([^\n\.]+)', context_lower)
            if match:
                answer = match.group(1).strip()
                confidence = 0.85

        elif "what medication" in question_lower:
            match = re.search(r'\b(aspirin|ibuprofen|amoxicillin|metformin)\b', context_lower)
            if match:
                answer = match.group(0)
                confidence = 0.9

        return JSONResponse(content={
            'success': True,
            'question': qa_request.question,
            'answer': answer,
            'confidence': confidence,
            'message': 'Question answering completed'
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"QA failed: {str(e)}")


@router.post("/compare-reports")
async def compare_medical_reports(
    comparison_request: TextComparisonRequest
):
    """
    Compare two medical reports for similarity or differences.
    (This is a placeholder and would require sentence embeddings in production)
    """
    try:
        # Placeholder logic using simple word overlap
        words1 = set(comparison_request.text1.lower().split())
        words2 = set(comparison_request.text2.lower().split())

        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        similarity = intersection / union if union > 0 else 0

        differences1 = list(words1.difference(words2))
        differences2 = list(words2.difference(words1))

        return JSONResponse(content={
            'success': True,
            'comparison': {
                'similarity_score': round(similarity, 3),
                'unique_to_text1': differences1[:20], # Limit output
                'unique_to_text2': differences2[:20]
            },
            'message': 'Text comparison completed'
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Comparison failed: {str(e)}")


# ==================== UTILITY ENDPOINTS ====================

@router.get("/models/nlp/info")
async def get_nlp_models_info():
    """
    Get information about available Medical NLP models and capabilities.
    """
    models_info = {
        'comprehensive_analyzer': {
            'name': 'Comprehensive Medical Text Analyzer',
            'model': 'Rule-based + Keyword Matching',
            'features': [
                'Summarization',
                'Specialty Classification',
                'Diagnosis Extraction',
                'Named Entity Recognition',
                'Treatment Plan Extraction'
            ],
            'endpoints': ['/api/nlp/analyze-report']
        },
        'question_answering': {
            'name': 'Medical Question Answering',
            'model': 'Placeholder (requires fine-tuned BERT/T5)',
            'status': 'Development',
            'endpoints': ['/api/nlp/question-answering']
        },
        'text_comparison': {
            'name': 'Medical Text Comparison',
            'model': 'Placeholder (requires sentence embeddings)',
            'status': 'Development',
            'endpoints': ['/api/nlp/compare-reports']
        }
    }

    return JSONResponse(content={
        'success': True,
        'models': models_info,
        'total_models': len(models_info)
    })
