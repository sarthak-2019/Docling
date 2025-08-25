import lancedb

# --------------------------------------------------------------
# Connect to the database
# --------------------------------------------------------------

print("Connecting to vector database...")
uri = "data/lancedb"
db = lancedb.connect(uri)


# --------------------------------------------------------------
# Load the table
# --------------------------------------------------------------

print("Loading document chunks...")
table = db.open_table("docling")

print(f"Database contains {table.count_rows()} chunks")


# --------------------------------------------------------------
# Search the table
# --------------------------------------------------------------

print("\n" + "="*50)
print("Testing search functionality...")
print("="*50)

query = "what's docling?"
print(f"Query: '{query}'")
print("\nSearching for relevant chunks...")

result = table.search(query=query, query_type="vector").limit(3)
results_df = result.to_pandas()

print(f"\n✅ Found {len(results_df)} relevant chunks:")
print("-" * 30)

for i, row in results_df.iterrows():
    print(f"\nChunk {i+1}:")
    print(f"Text: {row['text'][:200]}...")
    if row['metadata'] and 'filename' in row['metadata']:
        print(f"Source: {row['metadata']['filename']}")
    if row['metadata'] and 'page_numbers' in row['metadata']:
        print(f"Pages: {row['metadata']['page_numbers']}")

print("\n✅ Search test complete. Ready for chat interface!")
