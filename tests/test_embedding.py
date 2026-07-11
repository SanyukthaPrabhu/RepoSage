from backend.embeddings.embedding_model import EmbeddingModel

model = EmbeddingModel()

vector = model.embed_text(
    "Authenticate a user using username and password"
)
v1 = model.embed_text("login user")
v2 = model.embed_text("authenticate account")
v3 = model.embed_text("calculate sum")

print(type(vector))

print(vector.shape)

print(vector[:10])
print(v1.shape)
print(v2.shape)
print(v3.shape)