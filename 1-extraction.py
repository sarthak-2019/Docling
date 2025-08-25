from docling.document_converter import DocumentConverter

converter = DocumentConverter()

# --------------------------------------------------------------
# Process local PDF file
# --------------------------------------------------------------

print("Processing local PDF: 2408.09869v5.pdf...")
result = converter.convert("2408.09869v5.pdf")

if result.document:
    document = result.document
    markdown_output = document.export_to_markdown()
    json_output = document.export_to_dict()
    
    print("✅ PDF processing successful!")
    print(f"Document length: {len(markdown_output)} characters")
    print("\nFirst 500 characters:")
    print(markdown_output[:500])
    print("="*50)
    print("✅ Document extraction complete. Ready for chunking!")
else:
    print("❌ Failed to process document")

