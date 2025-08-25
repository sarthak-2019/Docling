from typing import List

import lancedb
from docling.chunking import HybridChunker
from docling.document_converter import DocumentConverter
from dotenv import load_dotenv
from lancedb.embeddings import get_registry
from lancedb.pydantic import LanceModel, Vector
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

# --------------------------------------------------------------
# Create a LanceDB database and table
# --------------------------------------------------------------

print("Setting up vector database...")
# Create a LanceDB database
db = lancedb.connect("data/lancedb")

# Get the OpenAI embedding function
func = get_registry().get("openai").create(name="text-embedding-3-large")

# Define a simplified metadata schema
class ChunkMetadata(LanceModel):
    """
    You must order the fields in alphabetical order.
    This is a requirement of the Pydantic implementation.
    """

    filename: str | None
    page_numbers: List[int] | None
    title: str | None

# Define the main Schema
class Chunks(LanceModel):
    text: str = func.SourceField()
    vector: Vector(func.ndims()) = func.VectorField()  # type: ignore
    metadata: ChunkMetadata

table = db.create_table("docling", schema=Chunks, mode="overwrite")

# --------------------------------------------------------------
# Prepare the chunks for the table
# --------------------------------------------------------------

print("Preparing chunks with metadata...")
# Create table with processed chunks
processed_chunks = [
    {
        "text": chunk.text,
        "metadata": {
            "filename": chunk.meta.origin.filename,
            "page_numbers": [
                page_no
                for page_no in sorted(
                    set(
                        prov.page_no
                        for item in chunk.meta.doc_items
                        for prov in item.prov
                    )
                )
            ]
            or None,
            "title": chunk.meta.headings[0] if chunk.meta.headings else None,
        },
    }
    for chunk in chunks
]

# --------------------------------------------------------------
# Add the chunks to the table (automatically embeds the text)
# --------------------------------------------------------------

print("Creating embeddings and storing in database...")
table.add(processed_chunks)

print(f"✅ Successfully stored {table.count_rows()} chunks in the database")
print("✅ Database setup complete. Ready for search!")
