import requests

# Health check
response = requests.get("http://localhost:8000/rag/health")
print("✅ Health:", response.json())

# Ask a question
payload = {"question": "What is FastAPI?", "user_id": "user_1"}
response = requests.post("http://localhost:8000/rag/ask", json=payload)
data = response.json()

print("\n🤖 Question:", data["question"])
print("\n📝 Answer:", data["answer"])
print("\n🔍 Steps:")
for step in data["steps"]:
    print(f"  - {step}")
print("\n📚 Sources:", data["sources"])
print("\n🔬 Hallucination Check:", data["hallucination_check"])