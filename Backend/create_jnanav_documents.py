#!/usr/bin/env python3

import os
import django
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.models import VerificationDocument, UserProfile
from django.core.files.base import ContentFile

def create_sample_documents_for_jnanav():
    """Create sample documents for the jnanavraj user"""
    
    print('=== CREATING SAMPLE DOCUMENTS FOR JNANAV RAJ ===')
    
    # Get the jnanavraj user
    try:
        jnanav_profile = UserProfile.objects.get(user__username='jnanavraj')
        print(f'Found user: {jnanav_profile.user.username}')
        print(f'Organization: {jnanav_profile.organization_name}')
        print(f'Status: {jnanav_profile.status}')
    except UserProfile.DoesNotExist:
        print('❌ jnanavraj user not found')
        return
    
    # Create simple PDF documents
    documents = [
        {
            'name': 'registration_certificate.pdf',
            'type': 'registration_certificate',
            'content': 'REGISTRATION CERTIFICATE\n\nJnanav RAJ Foundation\nRegistration No: JRF/2023/001\nDate: 15th March 2023\n\nThis certifies that Jnanav RAJ Foundation is registered as a non-profit organization.'
        },
        {
            'name': '12a_certificate.pdf',
            'type': '12a_certificate',
            'content': '12A TAX EXEMPTION CERTIFICATE\n\nJnanav RAJ Foundation\nCertificate No: 12A/2023/JRF/001\nPAN: AABCJ1234F\n\nThis organization is exempt from income tax under Section 12A.'
        },
        {
            'name': 'audit_report.pdf',
            'type': 'audit_report',
            'content': 'AUDIT REPORT\n\nJnanav RAJ Foundation\nFinancial Year: 2022-23\n\nIncome: ₹10,00,000\nExpenses: ₹9,50,000\nSurplus: ₹50,000\n\nAudited by: CA Sharma & Associates'
        }
    ]
    
    for doc_info in documents:
        print(f'\nCreating {doc_info["name"]}...')
        
        # Create a simple PDF
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Add content
        for line in doc_info['content'].split('\n'):
            if line.strip():
                story.append(Paragraph(line, styles['Normal']))
            story.append(Spacer(1, 12))
        
        doc.build(story)
        pdf_content = buffer.getvalue()
        buffer.close()
        
        # Delete existing document if it exists
        existing_docs = VerificationDocument.objects.filter(
            profile=jnanav_profile,
            document_name=doc_info['name']
        )
        if existing_docs.exists():
            existing_docs.delete()
            print(f'  Deleted existing {doc_info["name"]}')
        
        # Create new document
        pdf_file = ContentFile(pdf_content, name=doc_info['name'])
        
        new_doc = VerificationDocument.objects.create(
            profile=jnanav_profile,
            document_name=doc_info['name'],
            document_type=doc_info['type'],
            document_file=pdf_file,
            file_size=len(pdf_content)
        )
        
        print(f'  ✅ Created {doc_info["name"]} ({len(pdf_content)} bytes)')
    
    # Verify documents were created
    print('\n=== VERIFICATION ===')
    docs = VerificationDocument.objects.filter(profile=jnanav_profile)
    print(f'Total documents for {jnanav_profile.organization_name}: {docs.count()}')
    
    for doc in docs:
        print(f'  - {doc.document_name} ({doc.file_size} bytes)')
    
    print('\n✅ Sample documents created successfully!')
    print('\nNow you can:')
    print('1. Login as admin')
    print('2. Go to NGO Verification page')
    print('3. You should see "Jnanav RAJ Foundation" with 3 documents')
    print('4. Click on any document to view the content')

if __name__ == '__main__':
    create_sample_documents_for_jnanav()