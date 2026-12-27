from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from config import MODEL_NAME

load_dotenv(dotenv_path="../.env")
print("Connecting to Gemini...")
llm = ChatGoogleGenerativeAI(model=MODEL_NAME, max_retries=2)
print("Sending test message...")
response = llm.invoke("Reply with the word ready.")
print("Response:", response.content)
