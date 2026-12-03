#!/usr/bin/env python3

import os
import django
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.units import inch
from io import BytesIO
import datetime

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.models import VerificationDocument, UserProfile
from django.core.files.base import ContentFile

def create_registration_certificate_pdf():
    """Create a realistic NGO registration certificate PDF"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    # Title style
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=1,  # Center alignment
        textColor=colors.darkblue
    )
    
    # Header
    story.append(Paragraph("GOVERNMENT OF KARNATAKA", title_style))
    story.append(Paragraph("REGISTRAR OF SOCIETIES", styles['Heading2']))
    story.append(Spacer(1, 20))
    
    # Certificate title
    cert_title = ParagraphStyle(
        'CertTitle',
        parent=styles['Heading1'],
        fontSize=16,
        spaceAfter=20,
        alignment=1,
        textColor=colors.red
    )
    story.append(Paragraph("CERTIFICATE OF REGISTRATION", cert_title))
    story.append(Spacer(1, 20))
    
    # Certificate content
    content = [
        f"Registration Number: <b>SOC/2023/KA/007891</b>",
        f"Date of Registration: <b>15th March 2023</b>",
        "",
        "This is to certify that <b>'JNANAV RAJ FOUNDATION'</b> has been registered under the Karnataka Societies Registration Act, 1960.",
        "",
        "<b>Registered Office:</b><br/>123, Education Street<br/>Bangalore, Karnataka - 560001",
        "",
        "<b>Objectives:</b> Education, Healthcare, and Social Welfare for underprivileged communities",
        "",
        "<b>Founder/President:</b> Jnanav Raj C P",
        "<b>Secretary:</b> Raj Kumar",
        "<b>Treasurer:</b> Priya Sharma",
        "",
        "This certificate is valid and the society is authorized to operate as per the provisions of the Karnataka Societies Registration Act.",
        "",
        "The society shall maintain proper books of accounts and submit annual returns as required by law.",
    ]
    
    for line in content:
        if line:
            story.append(Paragraph(line, styles['Normal']))
        story.append(Spacer(1, 12))
    
    # Signature section
    story.append(Spacer(1, 40))
    signature_data = [
        ['Date: 15th March 2023', 'Registrar of Societies'],
        ['Place: Bangalore', 'Government of Karnataka'],
        ['', '(Official Seal)']
    ]
    
    signature_table = Table(signature_data, colWidths=[3*inch, 3*inch])
    signature_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
    ]))
    story.append(signature_table)
    
    # Footer
    story.append(Spacer(1, 20))
    story.append(Paragraph("<i>This is a computer-generated certificate for demonstration purposes.</i>", 
                          ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, alignment=1)))
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

def create_12a_certificate_pdf():
    """Create a realistic 12A tax exemption certificate PDF"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    # Header
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=1,
        textColor=colors.darkblue
    )
    
    story.append(Paragraph("INCOME TAX DEPARTMENT", title_style))
    story.append(Paragraph("GOVERNMENT OF INDIA", styles['Heading2']))
    story.append(Spacer(1, 20))
    
    # Certificate title
    cert_title = ParagraphStyle(
        'CertTitle',
        parent=styles['Heading1'],
        fontSize=16,
        spaceAfter=20,
        alignment=1,
        textColor=colors.red
    )
    story.append(Paragraph("CERTIFICATE UNDER SECTION 12A", cert_title))
    story.append(Paragraph("INCOME TAX ACT, 1961", cert_title))
    story.append(Spacer(1, 30))
    
    # Certificate details table
    cert_data = [
        ['Certificate No:', 'AABCJ1234F-12A/2023/007891'],
        ['Date of Issue:', '20th March 2023'],
        ['Valid From:', '01st April 2023'],
        ['PAN:', 'AABCJ1234F'],
        ['Assessment Year:', '2023-24 onwards']
    ]
    
    cert_table = Table(cert_data, colWidths=[2*inch, 4*inch])
    cert_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(cert_table)
    story.append(Spacer(1, 20))
    
    # Main content
    content = [
        "This is to certify that <b>'JNANAV RAJ FOUNDATION'</b> having its registered office at:",
        "",
        "<b>Address:</b><br/>123, Education Street<br/>Bangalore, Karnataka - 560001",
        "",
        "is hereby granted exemption under Section 12A of the Income Tax Act, 1961.",
        "",
        "<b>Nature of Activities:</b> Education, Healthcare, Social Welfare",
        "",
        "<b>Conditions:</b>",
        "1. The institution shall maintain proper books of accounts",
        "2. The institution shall not carry on any activity for profit",
        "3. The institution shall apply its income solely for charitable purposes",
        "4. Annual returns shall be filed as required under the Act",
        "",
        "<b>Validity:</b> This certificate is valid subject to compliance with the provisions of Section 12A and other applicable sections of the Income Tax Act, 1961.",
    ]
    
    for line in content:
        if line:
            story.append(Paragraph(line, styles['Normal']))
        story.append(Spacer(1, 8))
    
    # Signature
    story.append(Spacer(1, 40))
    story.append(Paragraph("Commissioner of Income Tax<br/>Bangalore", 
                          ParagraphStyle('Signature', parent=styles['Normal'], alignment=2)))
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

def create_80g_certificate_pdf():
    """Create a realistic 80G tax deduction certificate PDF"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    # Header
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=1,
        textColor=colors.darkblue
    )
    
    story.append(Paragraph("INCOME TAX DEPARTMENT", title_style))
    story.append(Paragraph("GOVERNMENT OF INDIA", styles['Heading2']))
    story.append(Spacer(1, 20))
    
    # Certificate title
    cert_title = ParagraphStyle(
        'CertTitle',
        parent=styles['Heading1'],
        fontSize=16,
        spaceAfter=20,
        alignment=1,
        textColor=colors.red
    )
    story.append(Paragraph("CERTIFICATE UNDER SECTION 80G", cert_title))
    story.append(Paragraph("INCOME TAX ACT, 1961", cert_title))
    story.append(Spacer(1, 30))
    
    # Highlight box
    highlight_style = ParagraphStyle(
        'Highlight',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.darkgreen,
        backColor=colors.lightgreen,
        borderColor=colors.green,
        borderWidth=1,
        leftIndent=10,
        rightIndent=10,
        spaceAfter=20
    )
    
    story.append(Paragraph("<b>IMPORTANT:</b> Donations made to this organization are eligible for tax deduction under Section 80G of the Income Tax Act, 1961.", highlight_style))
    
    # Organization details
    org_data = [
        ['Organization Name:', 'Jnanav Raj Foundation'],
        ['Registration No:', 'SOC/2023/KA/007891'],
        ['PAN:', 'AABCJ1234F'],
        ['80G Registration No:', '80G/2023/BANG/007891'],
        ['Certificate Date:', '25th March 2023'],
        ['Valid From:', 'Assessment Year 2023-24 onwards']
    ]
    
    org_table = Table(org_data, colWidths=[2.5*inch, 3.5*inch])
    org_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightblue),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(org_table)
    story.append(Spacer(1, 20))
    
    # Deduction details
    deduction_data = [
        ['Deduction Available:', '50% of donation amount'],
        ['Maximum Deduction:', 'As per Income Tax Act provisions'],
        ['Applicable For:', 'Individual and Corporate donors'],
        ['Mode of Payment:', 'Cheque/DD/Online Transfer only']
    ]
    
    deduction_table = Table(deduction_data, colWidths=[2.5*inch, 3.5*inch])
    deduction_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightyellow),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(deduction_table)
    story.append(Spacer(1, 20))
    
    # Conditions
    story.append(Paragraph("<b>Conditions:</b>", styles['Heading3']))
    conditions = [
        "1. This certificate is valid subject to the organization complying with the conditions of Section 80G",
        "2. The organization must maintain proper books of accounts and records",
        "3. Annual returns must be filed as required under the Income Tax Act",
        "4. Donations must be made by account payee cheque/draft or online transfer",
        "5. Cash donations are not eligible for deduction under Section 80G"
    ]
    
    for condition in conditions:
        story.append(Paragraph(condition, styles['Normal']))
        story.append(Spacer(1, 8))
    
    # Signature
    story.append(Spacer(1, 30))
    story.append(Paragraph("Commissioner of Income Tax<br/>Bangalore<br/>(Official Seal)", 
                          ParagraphStyle('Signature', parent=styles['Normal'], alignment=2)))
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

def create_audit_report_pdf():
    """Create a realistic audit report PDF"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    # Header
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=1,
        textColor=colors.darkblue
    )
    
    story.append(Paragraph("INDEPENDENT AUDITOR'S REPORT", title_style))
    story.append(Spacer(1, 20))
    
    # Audit firm details
    story.append(Paragraph("<b>M/s. SHARMA & ASSOCIATES</b><br/>Chartered Accountants<br/>Bangalore - 560001", styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Report details
    story.append(Paragraph(f"<b>Date:</b> {datetime.date.today().strftime('%d %B %Y')}", styles['Normal']))
    story.append(Paragraph("<b>To:</b> The Board of Trustees, Jnanav Raj Foundation", styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Opinion
    story.append(Paragraph("<b>OPINION</b>", styles['Heading3']))
    opinion_text = """
    We have audited the financial statements of Jnanav Raj Foundation, which comprise the balance sheet as at 31st March 2023, 
    and the income and expenditure account for the year then ended, and notes to the financial statements, including a summary 
    of significant accounting policies and other explanatory information.
    
    In our opinion and to the best of our information and according to the explanations given to us, the aforesaid financial 
    statements give a true and fair view in conformity with the accounting principles generally accepted in India.
    """
    story.append(Paragraph(opinion_text, styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Financial Summary
    story.append(Paragraph("<b>FINANCIAL SUMMARY FOR THE YEAR 2022-23</b>", styles['Heading3']))
    
    financial_data = [
        ['INCOME', 'Amount (₹)'],
        ['Donations Received', '15,50,000'],
        ['Grants from Government', '8,00,000'],
        ['Interest on Fixed Deposits', '75,000'],
        ['Other Income', '25,000'],
        ['Total Income', '24,50,000'],
        ['', ''],
        ['EXPENDITURE', 'Amount (₹)'],
        ['Program Expenses', '18,00,000'],
        ['Administrative Expenses', '3,50,000'],
        ['Fundraising Expenses', '1,20,000'],
        ['Other Expenses', '80,000'],
        ['Total Expenditure', '23,50,000'],
        ['', ''],
        ['Surplus for the year', '1,00,000']
    ]
    
    financial_table = Table(financial_data, colWidths=[3*inch, 2*inch])
    financial_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('BACKGROUND', (0, 6), (-1, 6), colors.grey),
        ('TEXTCOLOR', (0, 6), (-1, 6), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('BACKGROUND', (0, -1), (-1, -1), colors.lightgreen)
    ]))
    story.append(financial_table)
    story.append(Spacer(1, 20))
    
    # Key observations
    story.append(Paragraph("<b>KEY OBSERVATIONS</b>", styles['Heading3']))
    observations = [
        "• The organization has maintained proper books of accounts",
        "• All donations have been properly accounted for and utilized for charitable purposes",
        "• The organization has complied with the provisions of Income Tax Act",
        "• Administrative expenses are within reasonable limits (14.3% of total income)",
        "• The organization has maintained transparency in financial reporting"
    ]
    
    for obs in observations:
        story.append(Paragraph(obs, styles['Normal']))
        story.append(Spacer(1, 8))
    
    # Signature
    story.append(Spacer(1, 40))
    story.append(Paragraph("For M/s. SHARMA & ASSOCIATES<br/>Chartered Accountants<br/><br/>CA. Rajesh Sharma<br/>Partner<br/>Membership No: 123456", 
                          ParagraphStyle('Signature', parent=styles['Normal'], alignment=2)))
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

def update_documents_with_realistic_pdfs():
    """Replace existing test documents with realistic PDFs"""
    
    print("=== CREATING REALISTIC PDF DOCUMENTS ===")
    
    # Get the NGO profile
    try:
        ngo_profile = UserProfile.objects.get(id=41, role='Benificiary')
        print(f"Found NGO: {ngo_profile.organization_name}")
    except UserProfile.DoesNotExist:
        print("NGO profile not found")
        return
    
    # Document mappings
    documents_to_create = [
        {
            'name': 'registration_certificate.pdf',
            'type': 'registration_certificate',
            'creator': create_registration_certificate_pdf,
            'description': 'Society Registration Certificate'
        },
        {
            'name': '12a_certificate.pdf',
            'type': '12a_certificate', 
            'creator': create_12a_certificate_pdf,
            'description': '12A Tax Exemption Certificate'
        },
        {
            'name': '80g_certificate.pdf',
            'type': '80g_certificate',
            'creator': create_80g_certificate_pdf,
            'description': '80G Tax Deduction Certificate'
        },
        {
            'name': 'audit_report_test.pdf',
            'type': 'audit_report',
            'creator': create_audit_report_pdf,
            'description': 'Annual Audit Report'
        }
    ]
    
    for doc_info in documents_to_create:
        print(f"\nCreating {doc_info['description']}...")
        
        try:
            # Generate PDF content
            pdf_content = doc_info['creator']()
            
            # Delete existing document if it exists
            existing_docs = VerificationDocument.objects.filter(
                profile=ngo_profile,
                document_name=doc_info['name']
            )
            if existing_docs.exists():
                existing_docs.delete()
                print(f"Deleted existing {doc_info['name']}")
            
            # Create new document
            pdf_file = ContentFile(pdf_content, name=doc_info['name'])
            
            new_doc = VerificationDocument.objects.create(
                profile=ngo_profile,
                document_name=doc_info['name'],
                document_type=doc_info['type'],
                document_file=pdf_file,
                file_size=len(pdf_content)
            )
            
            print(f"✓ Created {doc_info['name']} ({len(pdf_content)} bytes)")
            print(f"  File path: {new_doc.document_file.path}")
            
        except Exception as e:
            print(f"✗ Error creating {doc_info['name']}: {e}")
    
    print("\n=== DOCUMENT CREATION COMPLETE ===")
    
    # List all documents
    print("\nCurrent documents in database:")
    docs = VerificationDocument.objects.filter(profile=ngo_profile)
    for doc in docs:
        print(f"- {doc.document_name} ({doc.file_size} bytes) - {doc.document_type}")

if __name__ == '__main__':
    try:
        update_documents_with_realistic_pdfs()
    except ImportError as e:
        print(f"Error: {e}")
        print("Please install reportlab: pip install reportlab")
    except Exception as e:
        print(f"Error: {e}")