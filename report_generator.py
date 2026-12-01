"""
📊 TEST REPORT GENERATOR
Generates comprehensive Excel reports for RAG test execution results
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import io
import json


class ReportGenerator:
    """
    Generates Excel reports for test execution results
    Supports:
    - Test execution summary
    - Detailed test results
    - Pass/Fail analysis
    - Category-wise breakdown
    - Charts and visualizations
    """
    
    def __init__(self):
        """Initialize report generator"""
        # Try to import openpyxl for Excel generation
        try:
            import openpyxl
            from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
            from openpyxl.chart import BarChart, PieChart, Reference
            self.openpyxl = openpyxl
            self.Font = Font
            self.Alignment = Alignment
            self.PatternFill = PatternFill
            self.Border = Border
            self.Side = Side
            self.BarChart = BarChart
            self.PieChart = PieChart
            self.Reference = Reference
            self.excel_available = True
        except ImportError:
            print("[WARNING] openpyxl not installed. Excel reports disabled.")
            print("Install with: pip install openpyxl")
            self.excel_available = False
    
    def generate_excel_report(
        self,
        execution_results: List[Dict[str, Any]],
        evaluation_results: List[Dict[str, Any]],
        metadata: Optional[Dict[str, Any]] = None
    ) -> bytes:
        """
        Generate comprehensive Excel report
        
        Args:
            execution_results: List of test execution results
            evaluation_results: List of evaluation results
            metadata: Optional report metadata (title, description, etc.)
            
        Returns:
            Excel file as bytes
        """
        if not self.excel_available:
            raise Exception("openpyxl not installed. Cannot generate Excel reports.")
        
        # Create workbook
        wb = self.openpyxl.Workbook()
        
        # Remove default sheet
        wb.remove(wb.active)
        
        # Add worksheets
        self._create_summary_sheet(wb, execution_results, evaluation_results, metadata)
        self._create_detailed_results_sheet(wb, execution_results, evaluation_results)
        self._create_category_analysis_sheet(wb, execution_results, evaluation_results)
        self._create_failed_tests_sheet(wb, execution_results, evaluation_results)
        
        # Save to bytes
        excel_bytes = io.BytesIO()
        wb.save(excel_bytes)
        excel_bytes.seek(0)
        
        return excel_bytes.getvalue()
    
    def _create_summary_sheet(
        self,
        wb,
        execution_results: List[Dict[str, Any]],
        evaluation_results: List[Dict[str, Any]],
        metadata: Optional[Dict[str, Any]]
    ):
        """Create summary overview sheet"""
        ws = wb.create_sheet("📊 Summary")
        
        # Title
        ws['A1'] = "RAG Test Execution Report"
        ws['A1'].font = self.Font(size=16, bold=True, color="1F4788")
        ws.merge_cells('A1:F1')
        ws['A1'].alignment = self.Alignment(horizontal='center')
        
        # Metadata
        row = 3
        if metadata:
            ws[f'A{row}'] = f"Report Generated: {metadata.get('timestamp', datetime.now().isoformat())}"
            row += 1
            if 'description' in metadata:
                ws[f'A{row}'] = f"Description: {metadata['description']}"
                row += 1
        
        row += 1
        
        # Calculate metrics
        total_tests = len(execution_results)
        passed_tests = sum(1 for e in evaluation_results if e.get('pass', False))
        failed_tests = total_tests - passed_tests
        pass_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        avg_execution_time = sum(e.get('execution_time_seconds', 0) for e in execution_results) / total_tests if total_tests > 0 else 0
        avg_score = sum(e.get('score', 0) for e in evaluation_results) / total_tests if total_tests > 0 else 0
        
        # Metrics table
        headers = ['Metric', 'Value']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row, col, header)
            cell.font = self.Font(bold=True, color="FFFFFF")
            cell.fill = self.PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            cell.alignment = self.Alignment(horizontal='center')
        
        row += 1
        
        metrics = [
            ('Total Tests Executed', total_tests),
            ('Tests Passed ✅', passed_tests),
            ('Tests Failed ❌', failed_tests),
            ('Pass Rate', f"{pass_rate:.1f}%"),
            ('Average Execution Time', f"{avg_execution_time:.2f}s"),
            ('Average Score', f"{avg_score:.1f}/100")
        ]
        
        for metric_name, metric_value in metrics:
            ws.cell(row, 1, metric_name).font = self.Font(bold=True)
            ws.cell(row, 2, metric_value)
            row += 1
        
        # Auto-size columns
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 20
    
    def _create_detailed_results_sheet(
        self,
        wb,
        execution_results: List[Dict[str, Any]],
        evaluation_results: List[Dict[str, Any]]
    ):
        """Create detailed results sheet"""
        ws = wb.create_sheet("📋 Detailed Results")
        
        # Headers
        headers = ['Test ID', 'Test Case', 'Category', 'Status', 'Pass/Fail', 'Score', 'Execution Time', 'Issues']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(1, col, header)
            cell.font = self.Font(bold=True, color="FFFFFF")
            cell.fill = self.PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            cell.alignment = self.Alignment(horizontal='center')
        
        # Data rows
        row = 2
        for exec_result, eval_result in zip(execution_results, evaluation_results):
            ws.cell(row, 1, exec_result.get('test_id', 'N/A'))
            ws.cell(row, 2, exec_result.get('test_case', 'N/A'))
            ws.cell(row, 3, exec_result.get('metadata', {}).get('category', 'Unknown'))
            ws.cell(row, 4, exec_result.get('status', 'unknown'))
            
            # Pass/Fail cell with color
            pass_fail = '✅ PASS' if eval_result.get('pass', False) else '❌ FAIL'
            pass_cell = ws.cell(row, 5, pass_fail)
            if eval_result.get('pass', False):
                pass_cell.fill = self.PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
            else:
                pass_cell.fill = self.PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
            
            ws.cell(row, 6, f"{eval_result.get('score', 0):.1f}")
            ws.cell(row, 7, f"{exec_result.get('execution_time_seconds', 0):.2f}s")
            ws.cell(row, 8, ', '.join(eval_result.get('issues', [])))
            
            row += 1
        
        # Auto-size columns
        for col in range(1, 9):
            ws.column_dimensions[chr(64 + col)].width = 20
        ws.column_dimensions['B'].width = 40
        ws.column_dimensions['H'].width = 50
    
    def _create_category_analysis_sheet(
        self,
        wb,
        execution_results: List[Dict[str, Any]],
        evaluation_results: List[Dict[str, Any]]
    ):
        """Create category-wise analysis sheet"""
        ws = wb.create_sheet("📊 Category Analysis")
        
        # Group by category
        category_stats = {}
        for exec_result, eval_result in zip(execution_results, evaluation_results):
            category = exec_result.get('metadata', {}).get('category', 'Unknown')
            
            if category not in category_stats:
                category_stats[category] = {
                    'total': 0,
                    'passed': 0,
                    'failed': 0,
                    'avg_score': 0,
                    'scores': []
                }
            
            category_stats[category]['total'] += 1
            if eval_result.get('pass', False):
                category_stats[category]['passed'] += 1
            else:
                category_stats[category]['failed'] += 1
            category_stats[category]['scores'].append(eval_result.get('score', 0))
        
        # Calculate averages
        for category in category_stats:
            scores = category_stats[category]['scores']
            category_stats[category]['avg_score'] = sum(scores) / len(scores) if scores else 0
        
        # Headers
        headers = ['Category', 'Total Tests', 'Passed', 'Failed', 'Pass Rate', 'Avg Score']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(1, col, header)
            cell.font = self.Font(bold=True, color="FFFFFF")
            cell.fill = self.PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            cell.alignment = self.Alignment(horizontal='center')
        
        # Data rows
        row = 2
        for category, stats in sorted(category_stats.items()):
            pass_rate = (stats['passed'] / stats['total'] * 100) if stats['total'] > 0 else 0
            
            ws.cell(row, 1, category)
            ws.cell(row, 2, stats['total'])
            ws.cell(row, 3, stats['passed'])
            ws.cell(row, 4, stats['failed'])
            ws.cell(row, 5, f"{pass_rate:.1f}%")
            ws.cell(row, 6, f"{stats['avg_score']:.1f}")
            
            row += 1
        
        # Auto-size columns
        ws.column_dimensions['A'].width = 40
        for col in range(2, 7):
            ws.column_dimensions[chr(64 + col)].width = 15
    
    def _create_failed_tests_sheet(
        self,
        wb,
        execution_results: List[Dict[str, Any]],
        evaluation_results: List[Dict[str, Any]]
    ):
        """Create failed tests analysis sheet"""
        ws = wb.create_sheet("❌ Failed Tests")
        
        # Headers
        headers = ['Test ID', 'Test Case', 'Category', 'Score', 'Issues', 'Reasoning']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(1, col, header)
            cell.font = self.Font(bold=True, color="FFFFFF")
            cell.fill = self.PatternFill(start_color="C00000", end_color="C00000", fill_type="solid")
            cell.alignment = self.Alignment(horizontal='center')
        
        # Data rows - only failed tests
        row = 2
        for exec_result, eval_result in zip(execution_results, evaluation_results):
            if not eval_result.get('pass', False):
                ws.cell(row, 1, exec_result.get('test_id', 'N/A'))
                ws.cell(row, 2, exec_result.get('test_case', 'N/A'))
                ws.cell(row, 3, exec_result.get('metadata', {}).get('category', 'Unknown'))
                ws.cell(row, 4, f"{eval_result.get('score', 0):.1f}")
                ws.cell(row, 5, ', '.join(eval_result.get('issues', [])))
                ws.cell(row, 6, eval_result.get('reasoning', ''))
                
                row += 1
        
        # Auto-size columns
        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 40
        ws.column_dimensions['C'].width = 30
        ws.column_dimensions['D'].width = 10
        ws.column_dimensions['E'].width = 50
        ws.column_dimensions['F'].width = 60
    
    def generate_json_report(
        self,
        execution_results: List[Dict[str, Any]],
        evaluation_results: List[Dict[str, Any]],
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate JSON report for programmatic use
        
        Args:
            execution_results: List of test execution results
            evaluation_results: List of evaluation results
            metadata: Optional report metadata
            
        Returns:
            Complete report as dictionary
        """
        total_tests = len(execution_results)
        passed_tests = sum(1 for e in evaluation_results if e.get('pass', False))
        failed_tests = total_tests - passed_tests
        pass_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        # Category breakdown
        category_stats = {}
        for exec_result, eval_result in zip(execution_results, evaluation_results):
            category = exec_result.get('metadata', {}).get('category', 'Unknown')
            if category not in category_stats:
                category_stats[category] = {'total': 0, 'passed': 0, 'failed': 0}
            
            category_stats[category]['total'] += 1
            if eval_result.get('pass', False):
                category_stats[category]['passed'] += 1
            else:
                category_stats[category]['failed'] += 1
        
        return {
            'metadata': metadata or {'timestamp': datetime.now().isoformat()},
            'summary': {
                'total_tests': total_tests,
                'passed': passed_tests,
                'failed': failed_tests,
                'pass_rate': round(pass_rate, 2),
                'avg_execution_time': round(
                    sum(e.get('execution_time_seconds', 0) for e in execution_results) / total_tests if total_tests > 0 else 0,
                    2
                ),
                'avg_score': round(
                    sum(e.get('score', 0) for e in evaluation_results) / total_tests if total_tests > 0 else 0,
                    2
                )
            },
            'category_breakdown': category_stats,
            'detailed_results': [
                {
                    'test_id': exec_res.get('test_id'),
                    'test_case': exec_res.get('test_case'),
                    'category': exec_res.get('metadata', {}).get('category'),
                    'passed': eval_res.get('pass'),
                    'score': eval_res.get('score'),
                    'execution_time': exec_res.get('execution_time_seconds'),
                    'issues': eval_res.get('issues', [])
                }
                for exec_res, eval_res in zip(execution_results, evaluation_results)
            ]
        }


# Singleton instance
_report_generator = None


def get_report_generator() -> ReportGenerator:
    """Get singleton report generator instance"""
    global _report_generator
    if _report_generator is None:
        _report_generator = ReportGenerator()
    return _report_generator
