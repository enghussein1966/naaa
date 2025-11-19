"""
Report service for generating comparison reports
"""

import asyncio
from pathlib import Path
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from datetime import datetime
import json
import logging

from database.models import Comparison, ProcessingJob, ComparisonReport
from src.core.config import settings

logger = logging.getLogger(__name__)

class ReportService:
    """Service for generating comparison reports"""
    
    def __init__(self):
        self.reports_dir = settings.reports_dir
    
    async def generate_report(
        self, 
        comparison_id: int, 
        report_type: str, 
        db: Session
    ) -> ProcessingJob:
        """Start report generation job"""
        # Validate comparison exists
        comparison = db.query(Comparison).filter(Comparison.id == comparison_id).first()
        if not comparison:
            raise ValueError("Comparison not found")
        
        # Create processing job
        job = ProcessingJob(
            job_type="report_generation",
            status="pending",
            data={
                "comparison_id": comparison_id,
                "report_type": report_type
            }
        )
        
        db.add(job)
        db.commit()
        db.refresh(job)
        
        return job
    
    async def process_report(self, job_id: int, db: Session):
        """Process a report generation job"""
        job = db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
        if not job:
            return
        
        try:
            # Update job status
            job.status = "running"
            job.progress = 0.1
            db.commit()
            
            # Get job data
            data = job.data
            comparison_id = data["comparison_id"]
            report_type = data["report_type"]
            
            # Get comparison
            comparison = db.query(Comparison).filter(Comparison.id == comparison_id).first()
            if not comparison:
                raise ValueError("Comparison not found")
            
            job.progress = 0.3
            db.commit()
            
            # Generate report based on type
            if report_type == "pdf":
                report_path = await self._generate_pdf_report(comparison)
            elif report_type == "csv":
                report_path = await self._generate_csv_report(comparison)
            elif report_type == "json":
                report_path = await self._generate_json_report(comparison)
            elif report_type == "html":
                report_path = await self._generate_html_report(comparison)
            else:
                raise ValueError(f"Unsupported report type: {report_type}")
            
            job.progress = 0.8
            db.commit()
            
            # Create report record
            report = ComparisonReport(
                comparison_id=comparison_id,
                report_type=report_type,
                file_path=str(report_path),
                file_size=report_path.stat().st_size
            )
            
            db.add(report)
            db.commit()
            
            # Update job
            job.status = "completed"
            job.progress = 1.0
            job.data["report_path"] = str(report_path)
            job.completed_at = datetime.now()
            db.commit()
            
            logger.info(f"Report generation job {job_id} completed successfully")
            
        except Exception as e:
            logger.error(f"Report generation job {job_id} failed: {str(e)}")
            job.status = "failed"
            job.error_message = str(e)
            db.commit()
    
    async def _generate_pdf_report(self, comparison: Comparison) -> Path:
        """Generate PDF report"""
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.lib import colors
        
        # Create filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"comparison_report_{comparison.id}_{timestamp}.pdf"
        report_path = self.reports_dir / filename
        
        # Create PDF document
        doc = SimpleDocTemplate(str(report_path), pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1  # Center alignment
        )
        story.append(Paragraph("Multimodal Comparator Report", title_style))
        story.append(Spacer(1, 12))
        
        # Comparison details
        story.append(Paragraph("Comparison Details", styles['Heading2']))
        
        details_data = [
            ["Comparison ID", str(comparison.id)],
            ["Algorithm", comparison.algorithm_used],
            ["Similarity Score", f"{comparison.similarity_score:.4f}"],
            ["Created At", comparison.created_at.strftime("%Y-%m-%d %H:%M:%S")],
            ["Source Media", comparison.source_media.file_name],
            ["Target Media", comparison.target_media.file_name]
        ]
        
        details_table = Table(details_data, colWidths=[2*inch, 3*inch])
        details_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(details_table)
        story.append(Spacer(1, 12))
        
        # Results
        if comparison.results:
            story.append(Paragraph("Detailed Results", styles['Heading2']))
            results_text = json.dumps(comparison.results, indent=2)
            story.append(Paragraph(f"<pre>{results_text}</pre>", styles['Code']))
        
        # Build PDF
        doc.build(story)
        
        return report_path
    
    async def _generate_csv_report(self, comparison: Comparison) -> Path:
        """Generate CSV report"""
        import csv
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"comparison_report_{comparison.id}_{timestamp}.csv"
        report_path = self.reports_dir / filename
        
        with open(report_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Write headers
            writer.writerow([
                'Comparison ID', 'Algorithm', 'Similarity Score', 'Created At',
                'Source Media', 'Target Media', 'Results'
            ])
            
            # Write data
            writer.writerow([
                comparison.id,
                comparison.algorithm_used,
                comparison.similarity_score,
                comparison.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                comparison.source_media.file_name,
                comparison.target_media.file_name,
                json.dumps(comparison.results) if comparison.results else ""
            ])
        
        return report_path
    
    async def _generate_json_report(self, comparison: Comparison) -> Path:
        """Generate JSON report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"comparison_report_{comparison.id}_{timestamp}.json"
        report_path = self.reports_dir / filename
        
        report_data = {
            "comparison_id": comparison.id,
            "algorithm": comparison.algorithm_used,
            "similarity_score": comparison.similarity_score,
            "created_at": comparison.created_at.isoformat(),
            "source_media": {
                "id": comparison.source_media.id,
                "filename": comparison.source_media.file_name,
                "file_type": comparison.source_media.file_type,
                "metadata": comparison.source_media.metadata
            },
            "target_media": {
                "id": comparison.target_media.id,
                "filename": comparison.target_media.file_name,
                "file_type": comparison.target_media.file_type,
                "metadata": comparison.target_media.metadata
            },
            "detailed_results": comparison.results,
            "report_generated_at": datetime.now().isoformat()
        }
        
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        return report_path
    
    async def _generate_html_report(self, comparison: Comparison) -> Path:
        """Generate HTML report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"comparison_report_{comparison.id}_{timestamp}.html"
        report_path = self.reports_dir / filename
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Comparison Report - {comparison.id}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                .header {{ text-align: center; color: #333; }}
                .details {{ background-color: #f9f9f9; padding: 20px; border-radius: 5px; }}
                .results {{ margin-top: 20px; }}
                table {{ width: 100%; border-collapse: collapse; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
                pre {{ background-color: #f4f4f4; padding: 10px; overflow-x: auto; }}
            </style>
        </head>
        <body>
            <h1 class="header">Multimodal Comparator Report</h1>
            
            <div class="details">
                <h2>Comparison Details</h2>
                <table>
                    <tr><th>Comparison ID</th><td>{comparison.id}</td></tr>
                    <tr><th>Algorithm</th><td>{comparison.algorithm_used}</td></tr>
                    <tr><th>Similarity Score</th><td>{comparison.similarity_score:.4f}</td></tr>
                    <tr><th>Created At</th><td>{comparison.created_at.strftime("%Y-%m-%d %H:%M:%S")}</td></tr>
                    <tr><th>Source Media</th><td>{comparison.source_media.file_name}</td></tr>
                    <tr><th>Target Media</th><td>{comparison.target_media.file_name}</td></tr>
                </table>
            </div>
            
            <div class="results">
                <h2>Detailed Results</h2>
                <pre>{json.dumps(comparison.results, indent=2) if comparison.results else "No detailed results available"}</pre>
            </div>
            
            <footer>
                <p><em>Report generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</em></p>
            </footer>
        </body>
        </html>
        """
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return report_path