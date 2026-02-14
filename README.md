# Detailed Diagnostic Report (DDR) Generator

## Overview

The **DDR Generator** is a Python-based automation tool that creates a professional **Detailed Diagnostic Report (DDR)** from two input documents:

1. **Inspection Report (PDF)** 
2. **Thermal Imaging Report (PDF)** 

The system analyzes both reports using Claude AI and produces a structured, client-ready DDR in PDF format. This helps reduce manual reporting effort from hours to seconds and ensures consistent, professional output.

---

## How It Works

### Step 1: Document Reading
- Opens PDF files in binary mode
- Converts to base64 encoding (required for API transmission)

### Step 2: AI Analysis
- Sends both documents to Claude AI
- System prompt defines Claude's role as a building inspection expert
- User prompt specifies analysis requirements
- Claude reads, analyzes, and writes the report

### Step 3: Content Generation
- Claude extracts observations from both reports
- Cross-references thermal data with visual inspections
- Identifies patterns and root causes
- Assesses severity based on evidence
- Generates actionable recommendations
- Formats output in clean markdown

### Step 4: PDF Conversion
- Converts to ReportLab PDF elements
- Applies custom styling (fonts, colors, spacing)
- Generates professional PDF

---
