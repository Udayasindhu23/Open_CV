"""
Report Generation Utilities
Handles PDF and CSV report generation with defect analysis
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import List, Dict, Any
import io
import base64
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import cv2
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.io as pio

class ReportGenerator:
    """
    Generates comprehensive reports for defect detection results
    """
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom styles for PDF reports"""
        # Title style
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        )
        
        # Subtitle style
        self.subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=20,
            textColor=colors.darkblue
        )
        
        # Body style
        self.body_style = ParagraphStyle(
            'CustomBody',
            parent=self.styles['Normal'],
            fontSize=12,
            spaceAfter=12,
            alignment=TA_LEFT
        )
    
    def generate_pdf_report(self, history_data: pd.DataFrame, 
                          include_images: bool = True) -> bytes:
        """
        Generate comprehensive PDF report
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=1*inch)
        
        # Build content
        story = []
        
        # Title page
        story.append(Paragraph("AI-Powered Defect Detection Report", self.title_style))
        story.append(Spacer(1, 20))
        
        # Report metadata
        story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", self.body_style))
        story.append(Paragraph(f"Total Detections: {len(history_data)}", self.body_style))
        story.append(Spacer(1, 30))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", self.subtitle_style))
        summary = self._generate_summary(history_data)
        story.append(Paragraph(summary, self.body_style))
        story.append(Spacer(1, 20))
        
        # Statistics Table
        story.append(Paragraph("Detection Statistics", self.subtitle_style))
        stats_table = self._create_statistics_table(history_data)
        story.append(stats_table)
        story.append(Spacer(1, 20))
        
        # Detailed Results
        if not history_data.empty:
            story.append(Paragraph("Detailed Results", self.subtitle_style))
            results_table = self._create_results_table(history_data)
            story.append(results_table)
            story.append(Spacer(1, 20))
        
        # Charts and Visualizations
        story.append(Paragraph("Analytics", self.subtitle_style))
        
        # Add charts
        charts = self._generate_charts(history_data)
        for chart in charts:
            story.append(chart)
            story.append(Spacer(1, 20))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        
        return buffer.getvalue()
    
    def generate_csv_report(self, history_data: pd.DataFrame) -> str:
        """
        Generate CSV report with detailed data
        """
        # Add calculated columns
        enhanced_data = history_data.copy()
        
        # Add severity classification
        enhanced_data['severity'] = enhanced_data['defect_score'].apply(self._classify_severity)
        
        # Add timestamp formatting
        if 'timestamp' in enhanced_data.columns:
            enhanced_data['date'] = pd.to_datetime(enhanced_data['timestamp']).dt.date
            enhanced_data['time'] = pd.to_datetime(enhanced_data['timestamp']).dt.time
        
        # Reorder columns for better readability
        column_order = ['timestamp', 'date', 'time', 'method', 'defect_score', 
                       'severity', 'status', 'defect_count', 'confidence']
        
        # Only include columns that exist
        available_columns = [col for col in column_order if col in enhanced_data.columns]
        other_columns = [col for col in enhanced_data.columns if col not in available_columns]
        final_columns = available_columns + other_columns
        
        return enhanced_data[final_columns].to_csv(index=False)
    
    def generate_summary_report(self, history_data: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate summary statistics for dashboard
        """
        if history_data.empty:
            return {
                'total_detections': 0,
                'defective_count': 0,
                'non_defective_count': 0,
                'average_defect_score': 0,
                'severity_distribution': {},
                'method_performance': {},
                'trend_analysis': {}
            }
        
        # Basic statistics
        total_detections = len(history_data)
        defective_count = len(history_data[history_data['status'] == 'Defective'])
        non_defective_count = total_detections - defective_count
        average_defect_score = history_data['defect_score'].mean()
        
        # Severity distribution
        history_data['severity'] = history_data['defect_score'].apply(self._classify_severity)
        severity_distribution = history_data['severity'].value_counts().to_dict()
        
        # Method performance
        method_performance = {}
        if 'method' in history_data.columns:
            for method in history_data['method'].unique():
                method_data = history_data[history_data['method'] == method]
                method_performance[method] = {
                    'count': len(method_data),
                    'avg_score': method_data['defect_score'].mean(),
                    'defective_rate': len(method_data[method_data['status'] == 'Defective']) / len(method_data) * 100
                }
        
        # Trend analysis
        trend_analysis = {}
        if 'timestamp' in history_data.columns and len(history_data) > 1:
            history_data['date'] = pd.to_datetime(history_data['timestamp']).dt.date
            daily_stats = history_data.groupby('date').agg({
                'defect_score': ['mean', 'count'],
                'status': lambda x: (x == 'Defective').sum()
            }).round(2)
            
            trend_analysis = {
                'daily_average_scores': daily_stats[('defect_score', 'mean')].to_dict(),
                'daily_detection_counts': daily_stats[('defect_score', 'count')].to_dict(),
                'daily_defective_counts': daily_stats[('status', '<lambda>')].to_dict()
            }
        
        return {
            'total_detections': total_detections,
            'defective_count': defective_count,
            'non_defective_count': non_defective_count,
            'average_defect_score': round(average_defect_score, 2),
            'severity_distribution': severity_distribution,
            'method_performance': method_performance,
            'trend_analysis': trend_analysis
        }
    
    def _generate_summary(self, history_data: pd.DataFrame) -> str:
        """Generate executive summary text"""
        if history_data.empty:
            return "No detection data available for analysis."
        
        total = len(history_data)
        defective = len(history_data[history_data['status'] == 'Defective'])
        avg_score = history_data['defect_score'].mean()
        
        summary = f"""
        This report summarizes {total} defect detection analyses performed by the AI system.
        Of these detections, {defective} ({defective/total*100:.1f}%) were classified as defective,
        with an average defect score of {avg_score:.2f}%.
        
        The system utilized multiple detection methods including Canny edge detection,
        contour analysis, color-based detection, and blob detection to ensure comprehensive
        defect identification across various types of materials and surfaces.
        """
        
        return summary
    
    def _create_statistics_table(self, history_data: pd.DataFrame) -> Table:
        """Create statistics summary table"""
        if history_data.empty:
            data = [['No data available', '']]
        else:
            data = [
                ['Total Detections', str(len(history_data))],
                ['Defective Items', str(len(history_data[history_data['status'] == 'Defective']))],
                ['Non-Defective Items', str(len(history_data[history_data['status'] == 'Non-Defective']))],
                ['Average Defect Score', f"{history_data['defect_score'].mean():.2f}%"],
                ['Highest Defect Score', f"{history_data['defect_score'].max():.2f}%"],
                ['Lowest Defect Score', f"{history_data['defect_score'].min():.2f}%"],
                ['Average Confidence', f"{history_data['confidence'].mean():.2f}%"]
            ]
        
        table = Table(data, colWidths=[3*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        return table
    
    def _create_results_table(self, history_data: pd.DataFrame) -> Table:
        """Create detailed results table"""
        # Select and format columns for display
        display_columns = ['timestamp', 'method', 'defect_score', 'status', 'defect_count', 'confidence']
        available_columns = [col for col in display_columns if col in history_data.columns]
        
        if not available_columns:
            return Table([['No data available']])
        
        # Prepare data
        data = [available_columns]  # Header
        
        for _, row in history_data.head(20).iterrows():  # Limit to first 20 rows
            row_data = []
            for col in available_columns:
                value = row[col]
                if col == 'timestamp':
                    value = pd.to_datetime(value).strftime('%Y-%m-%d %H:%M')
                elif col in ['defect_score', 'confidence']:
                    value = f"{value:.2f}%"
                else:
                    value = str(value)
                row_data.append(value)
            data.append(row_data)
        
        table = Table(data, colWidths=[1.5*inch] * len(available_columns))
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8)
        ]))
        
        return table
    
    def _generate_charts(self, history_data: pd.DataFrame) -> List:
        """Generate charts for PDF report"""
        charts = []
        
        if history_data.empty:
            return charts
        
        # Create matplotlib figures and convert to images
        try:
            # Defect score distribution
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.hist(history_data['defect_score'], bins=20, alpha=0.7, color='skyblue', edgecolor='black')
            ax.set_xlabel('Defect Score (%)')
            ax.set_ylabel('Frequency')
            ax.set_title('Defect Score Distribution')
            ax.grid(True, alpha=0.3)
            
            # Save to buffer
            img_buffer = io.BytesIO()
            plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
            img_buffer.seek(0)
            
            # Add to report
            charts.append(Image(img_buffer, width=6*inch, height=4.5*inch))
            plt.close(fig)
            
            # Status pie chart
            fig, ax = plt.subplots(figsize=(6, 6))
            status_counts = history_data['status'].value_counts()
            ax.pie(status_counts.values, labels=status_counts.index, autopct='%1.1f%%', startangle=90)
            ax.set_title('Detection Status Distribution')
            
            img_buffer = io.BytesIO()
            plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
            img_buffer.seek(0)
            
            charts.append(Image(img_buffer, width=4*inch, height=4*inch))
            plt.close(fig)
            
        except Exception as e:
            print(f"Error generating charts: {e}")
        
        return charts
    
    def _classify_severity(self, defect_score: float) -> str:
        """Classify defect severity based on score"""
        if defect_score < 2:
            return 'Minor'
        elif defect_score < 10:
            return 'Moderate'
        else:
            return 'Severe'
    
    def export_detection_data(self, detection_result: Dict[str, Any], 
                            format_type: str = 'json') -> str:
        """
        Export single detection result in various formats
        """
        if format_type == 'json':
            return self._export_as_json(detection_result)
        elif format_type == 'csv':
            return self._export_as_csv(detection_result)
        else:
            raise ValueError(f"Unsupported format: {format_type}")
    
    def _export_as_json(self, detection_result: Dict[str, Any]) -> str:
        """Export detection result as JSON"""
        import json
        
        # Convert numpy arrays to lists for JSON serialization
        json_result = {}
        for key, value in detection_result.items():
            if isinstance(value, np.ndarray):
                json_result[key] = value.tolist()
            elif isinstance(value, np.integer):
                json_result[key] = int(value)
            elif isinstance(value, np.floating):
                json_result[key] = float(value)
            else:
                json_result[key] = value
        
        return json.dumps(json_result, indent=2, default=str)
    
    def _export_as_csv(self, detection_result: Dict[str, Any]) -> str:
        """Export detection result as CSV"""
        # Flatten the result dictionary
        flattened = {}
        for key, value in detection_result.items():
            if isinstance(value, (list, dict)):
                flattened[key] = str(value)
            else:
                flattened[key] = value
        
        # Create DataFrame and convert to CSV
        df = pd.DataFrame([flattened])
        return df.to_csv(index=False)
