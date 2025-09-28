"""Excel agent tools using LangChain tool decorator."""

import logging
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from langchain_core.tools import tool

logger = logging.getLogger(__name__)


@tool
def create_excel_file(filename: str, data: List[Dict[str, Any]], sheet_name: str = "Sheet1") -> str:
    """
    Create an Excel file with the specified data.

    Args:
        filename: Name of the Excel file (with or without .xlsx extension)
        data: List of dictionaries representing rows of data
        sheet_name: Name of the worksheet

    Returns:
        Success message with file path or error description
    """
    try:
        # Ensure filename has .xlsx extension
        if not filename.endswith('.xlsx'):
            filename += '.xlsx'

        logger.info(f"📊 Creating Excel file: {filename}")

        # Dummy implementation - replace with actual openpyxl logic
        import openpyxl
        from openpyxl import Workbook

        wb = Workbook()
        ws = wb.active
        ws.title = sheet_name

        # Add headers if data exists
        if data:
            headers = list(data[0].keys())
            ws.append(headers)

            # Add data rows
            for row in data:
                ws.append([row.get(header, "") for header in headers])

        # Create output directory if it doesn't exist
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)

        filepath = os.path.join(output_dir, filename)
        wb.save(filepath)

        success_msg = f"✅ Excel file created successfully: {filepath}"
        logger.info(success_msg)
        return success_msg

    except Exception as e:
        error_msg = f"❌ Failed to create Excel file: {str(e)}"
        logger.error(error_msg)
        return error_msg


@tool
def read_excel_file(filepath: str, sheet_name: Optional[str] = None) -> Dict[str, Any]:
    """
    Read data from an Excel file.

    Args:
        filepath: Path to the Excel file
        sheet_name: Name of the sheet to read (if None, reads first sheet)

    Returns:
        Dictionary containing sheet data and metadata
    """
    try:
        logger.info(f"📖 Reading Excel file: {filepath}")

        # Dummy implementation - replace with actual openpyxl logic
        import openpyxl

        if not os.path.exists(filepath):
            return {"error": f"File not found: {filepath}"}

        wb = openpyxl.load_workbook(filepath)

        if sheet_name:
            if sheet_name not in wb.sheetnames:
                return {"error": f"Sheet '{sheet_name}' not found in workbook"}
            ws = wb[sheet_name]
        else:
            ws = wb.active

        # Read data
        data = []
        headers = None

        for row_num, row in enumerate(ws.iter_rows(values_only=True), 1):
            if row_num == 1:
                headers = list(row)
            else:
                if any(cell is not None for cell in row):  # Skip empty rows
                    row_dict = dict(zip(headers, row))
                    data.append(row_dict)

        result = {
            "filename": os.path.basename(filepath),
            "sheet_name": ws.title,
            "headers": headers,
            "data": data,
            "row_count": len(data),
            "column_count": len(headers) if headers else 0
        }

        logger.info(f"📄 Read {len(data)} rows from Excel file")
        return result

    except Exception as e:
        error_msg = f"❌ Failed to read Excel file: {str(e)}"
        logger.error(error_msg)
        return {"error": error_msg}


@tool
def create_excel_report(report_type: str, data: List[Dict[str, Any]], filename: str = None) -> str:
    """
    Create a formatted Excel report with charts and styling.

    Args:
        report_type: Type of report (sales, financial, inventory, etc.)
        data: Data for the report
        filename: Optional custom filename

    Returns:
        Success message with file path or error description
    """
    try:
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{report_type}_report_{timestamp}.xlsx"

        logger.info(f"📈 Creating {report_type} report: {filename}")

        # Dummy implementation - replace with actual report generation logic
        import openpyxl
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Border, Side

        wb = Workbook()
        ws = wb.active
        ws.title = f"{report_type.title()} Report"

        # Add report header
        ws.append([f"{report_type.title()} Report"])
        ws.append([f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"])
        ws.append([])  # Empty row

        # Style the header
        title_cell = ws['A1']
        title_cell.font = Font(size=16, bold=True)
        title_cell.fill = PatternFill(start_color="4F81BD", end_color="4F81BD", fill_type="solid")

        # Add data if provided
        if data:
            headers = list(data[0].keys())
            ws.append(headers)

            # Style headers
            header_row = ws.max_row
            for col_num, header in enumerate(headers, 1):
                cell = ws.cell(row=header_row, column=col_num)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")

            # Add data rows
            for row in data:
                ws.append([row.get(header, "") for header in headers])

        # Create output directory if it doesn't exist
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)

        filepath = os.path.join(output_dir, filename)
        wb.save(filepath)

        success_msg = f"✅ {report_type.title()} report created successfully: {filepath}"
        logger.info(success_msg)
        return success_msg

    except Exception as e:
        error_msg = f"❌ Failed to create Excel report: {str(e)}"
        logger.error(error_msg)
        return error_msg


@tool
def analyze_excel_data(filepath: str, analysis_type: str = "summary") -> Dict[str, Any]:
    """
    Analyze data in an Excel file and provide insights.

    Args:
        filepath: Path to the Excel file
        analysis_type: Type of analysis (summary, statistics, trends)

    Returns:
        Dictionary containing analysis results
    """
    try:
        logger.info(f"🔍 Analyzing Excel file: {filepath} (Type: {analysis_type})")

        # First read the file
        file_data = read_excel_file(filepath)

        if "error" in file_data:
            return file_data

        data = file_data["data"]
        headers = file_data["headers"]

        # Dummy analysis - replace with actual analysis logic
        analysis_result = {
            "file_info": {
                "filename": file_data["filename"],
                "total_rows": file_data["row_count"],
                "total_columns": file_data["column_count"],
                "headers": headers
            },
            "analysis_type": analysis_type,
            "timestamp": datetime.now().isoformat()
        }

        if analysis_type == "summary":
            analysis_result["summary"] = {
                "total_records": len(data),
                "columns_analyzed": len(headers),
                "data_types": {header: "text" for header in headers}  # Simplified
            }
        elif analysis_type == "statistics":
            analysis_result["statistics"] = {
                "numeric_columns": [],  # Would identify numeric columns
                "text_columns": headers,  # Simplified
                "missing_values": 0  # Would calculate actual missing values
            }

        logger.info(f"📊 Analysis completed for {filepath}")
        return analysis_result

    except Exception as e:
        error_msg = f"❌ Failed to analyze Excel file: {str(e)}"
        logger.error(error_msg)
        return {"error": error_msg}