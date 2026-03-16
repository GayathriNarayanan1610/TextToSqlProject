import streamlit as st # creates the webapp UI - alternatives to Streamlit- Gradio, Flask, FastAPI, Dash
from langchain_community.utilities import SQLDatabase # connects to SQLDatabase
from langchain_ollama import ChatOllama # connects to local LLM llama3 via Ollama
from langchain_core.prompts import ChatPromptTemplate # formats prompts for LLM
from langchain_core.output_parsers import StrOutputParser # Extracts plain text output from the model

# Page Setup - UI
st.set_page_config(page_title="Text-to-SQL App", layout="centered")
st.title("Talk to your Database")
st.write("Ask questions about the student grades database in plain English.")

# Database connection - SQLite
db = SQLDatabase.from_uri("sqlite:///student_grades.db")

# Loading Local LLM (Ollama) - uses Llama3 via Ollama, temp=0 makes output deterministic (more accurate SQL, less randomness)
llm = ChatOllama(
    model = "llama3",
    temperature=0
)

# Create the Prompt Template (LCEL style)
prompt = ChatPromptTemplate.from_template("""
    You are a senior data analyst and SQL expert
    Given the database schema below, write a correct SQL query
    that answers the user's question.
    
    Rules:
    - Use only the tables and columns in the schema
    - Do NOT explain anything
    - Return ONLY the SQL query
    
    Schema:
    {schema}
    
    Question:
    {question}
""")

# Build the LCEL (LangChain Expression Language) Runnable Pipeline
sql_chain = (
    prompt
    | llm
    | StrOutputParser()
)

# Schema to retrieve table names, column names and dataypes, LLM needs this to generate SQL
schema = db.get_table_info()

# UI Input - creates text input field in the browser
question = st.text_input(
    "Enter your question:",
    placeholder = "e.g., Who scored the highest in Math?"
)

#Execution
if question:
    try:
        # Generate SQL
        sql_query = sql_chain.invoke(
            {
                "schema": schema,
                "question": question,
            }
        ).strip()

        # Show Generated SQL
        st.subheader("Generated SQL")
        st.code(sql_query, language="sql")

        # Execute SQL
        st.subheader("Result")
        result = db.run(sql_query)
        st.write(result)

    except Exception as e:
        st.error(f" Error: {e}")

# Footer
st.markdown("---")
st.caption("Powered by LangChain 1.x • Ollama • Llama 3 • Streamlit")