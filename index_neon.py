
import os
from dotenv import load_dotenv

# Load Neon credentials BEFORE importing rag_pgvector
load_dotenv(".env.neon", override=True)

# Neon requires SSL
os.environ["PGSSLMODE"] = "require"

from rag_pgvector import index_schemes

print("Indexing schemes into Neon...")
index_schemes()
print("Neon indexing completed!")
