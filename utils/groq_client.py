# groq_client.py
from langchain_groq import ChatGroq
from langchain.prompts import ChatPromptTemplate
from langchain.output_parsers import PydanticOutputParser # Import the parser
from models import ReviewResponse # Import your Pydantic model
from config import GROQ_API_KEY, MODEL_NAME

llm = ChatGroq(groq_api_key=GROQ_API_KEY, model_name=MODEL_NAME)

# Initialize the parser
parser = PydanticOutputParser(pydantic_object=ReviewResponse)

prompt = ChatPromptTemplate.from_template("""
You are a senior code reviewer. Review the following Git diff and provide inline review comments.

Rules:
- Focus only on code changes.
- Be concise but clear.
- Use inline comments format.
- Only include issues worth commenting (bugs, security, performance, readability).
- **CRITICAL:** The line numbers you provide MUST be for a line that has been ADDED or REMOVED in the diff. Do not comment on lines of code that have not changed.

{format_instructions}

CODE DIFF:
{diff}
""")

def review_code(diff: str):
    # Pass the format instructions to the prompt
    chain = prompt.partial(format_instructions=parser.get_format_instructions()) | llm | parser
    response = chain.invoke({"diff": diff})
    return response