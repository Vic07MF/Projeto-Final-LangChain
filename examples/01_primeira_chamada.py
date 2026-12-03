
import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

modelo = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_FAST_MODEL"),
    temperature=0.3,
    max_retries=0,
)

resposta = modelo.invoke(
    "Explique o que é LangChain em três frases."
)

print("\nRESPOSTA:")
print(resposta.content)

print("\nMETADADOS:")
print(resposta.usage_metadata)
