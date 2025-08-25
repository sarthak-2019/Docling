from docling.chunking import HybridChunker
from docling.document_converter import DocumentConverter
from dotenv import load_dotenv
from openai import OpenAI
from utils.tokenizer import OpenAITokenizerWrapper

load_dotenv()

# Initialize OpenAI client (make sure you have OPENAI_API_KEY in your environment variables)
client = OpenAI()

tokenizer = OpenAITokenizerWrapper()  # Load our custom tokenizer for OpenAI
MAX_TOKENS = 8191  # text-embedding-3-large's maximum context length

# --------------------------------------------------------------
# Extract the data from local PDF
# --------------------------------------------------------------

print("Processing local PDF: 2408.09869v5.pdf...")
converter = DocumentConverter()
result = converter.convert("2408.09869v5.pdf")

if not result.document:
    print("❌ Failed to process document")
    exit(1)

print("✅ PDF processed successfully!")

# --------------------------------------------------------------
# Apply hybrid chunking
# --------------------------------------------------------------

print("Creating smart chunks...")
chunker = HybridChunker(
    tokenizer=tokenizer,
    max_tokens=MAX_TOKENS,
    merge_peers=True,
)

chunk_iter = chunker.chunk(dl_doc=result.document)
chunks = list(chunk_iter)

print(f"✅ Created {len(chunks)} chunks")
print("✅ Chunking complete. Ready for embedding!")
