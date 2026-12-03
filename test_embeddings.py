from sentence_transformers import SentenceTransformer

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

text = "Check database service health and verify connection settings."

embedding = model.encode(text)

print("Original text:", text)
print("Embedding type:", type(embedding))
print("Embedding dimensions:", embedding.shape)
print("First 5 values:", embedding[:5])