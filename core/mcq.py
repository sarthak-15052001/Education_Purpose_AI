import os
import json
import pandas as pd
import traceback
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain, SequentialChain

load_dotenv()

# -------------------
# JSON Response Schema
# -------------------
RESPONSE_JSON = {
    "1": {
        "mcq": "multiple choice question",
        "options": {"a": "choice here", "b": "choice here", "c": "choice here", "d": "choice here"},
        "correct": "correct answer",
    },
    "2": {
        "mcq": "multiple choice question",
        "options": {"a": "choice here", "b": "choice here", "c": "choice here", "d": "choice here"},
        "correct": "correct answer",
    },
}

# -------------------
# Load API Key
# -------------------
KEY = os.getenv("GROQ_API_KEY")
print("✅ Groq API Key Loaded")

# -------------------
# Initialize Groq LLM
# -------------------
llm = ChatGroq(
    groq_api_key=KEY,
    model_name="llama-3.1-8b-instant",  # you can change to another model if needed
    temperature=0.5,
    max_tokens=None,
)

# -------------------
# Prompt 1: Quiz Generator
# -------------------
quiz_generation_prompt = PromptTemplate(
    input_variables=["text", "number", "subject", "tone", "response_json"],
    template="""
Text: {text}

You are an expert MCQ maker. Given the above text, it is your job to create a quiz of {number} multiple choice questions for 
{subject} students in {tone} tone. Make sure the questions are not repeated and check all the questions to be conforming to the text. 
Make sure to format your response like RESPONSE_JSON below and use it as a guide.
Ensure to make {number} MCQs.

### RESPONSE_JSON
{response_json}
""",
)

quiz_chain = LLMChain(llm=llm, prompt=quiz_generation_prompt, output_key="quiz", verbose=True)

# -------------------
# Prompt 2: Quiz Evaluator
# -------------------
quiz_evaluation_prompt = PromptTemplate(
    input_variables=["subject", "quiz"],
    template="""
You are an expert English grammarian and writer. Given a Multiple Choice Quiz for {subject} students,
you need to evaluate the complexity of the question and give a complete analysis of the quiz. 
Only use at max 50 words for complexity.
If the quiz is not at par with the cognitive and analytical abilities of the students, 
update the quiz questions which need to be changed and change the tone such that it perfectly fits the student abilities.

Quiz_MCQs:
{quiz}

Check from an expert English Writer of the above quiz:
""",
)

review_chain = LLMChain(llm=llm, prompt=quiz_evaluation_prompt, output_key="review", verbose=True)

# -------------------
# Sequential Chain (Quiz + Review)
# -------------------
generate_evaluate_chain = SequentialChain(
    chains=[quiz_chain, review_chain],
    input_variables=["text", "number", "subject", "tone", "response_json"],
    output_variables=["quiz", "review"],
    verbose=True,
)

# -------------------
# ✅ Function to Generate MCQs (Reusable by Django)
# -------------------
def generate_mcqs(text: str, number: int, subject: str, tone: str = "Simple"):
    """
    Generates and evaluates MCQs using LangChain and Groq LLM.
    Returns dict: {"quiz": quiz_json, "review": review_text}
    """
    try:
        response = generate_evaluate_chain(
            {
                "text": text,
                "number": number,
                "subject": subject,
                "tone": tone,
                "response_json": json.dumps(RESPONSE_JSON),
            }
        )

        quiz = response.get("quiz")
        review = response.get("review")

        return {"quiz": quiz, "review": review}

    except Exception as e:
        print("❌ Error generating MCQs:", str(e))
        traceback.print_exc()
        return {"error": str(e)}

# # -------------------
# # 🧪 Optional: Run Locally for Testing Only
# # -------------------
# if __name__ == "__main__":
#     try:
#         file_path = r"C:\Users\sarth\OneDrive\Documents\Python Programes(Sarthak)\Generative AI Tutorial\MCQ_Generator_Project\data.txt"
#         with open(file_path, 'r', encoding='utf-8') as file:
#             sample_text = file.read()

#         print("🔹 Running local test...")
#         result = generate_mcqs(sample_text, 5, "Machine Learning", "Simple")
#         print("\n🔹 Quiz JSON Output:\n", result.get("quiz"))
#         print("\n🔹 Review:\n", result.get("review"))

#     except Exception as e:
#         print("Error running test:", e)
