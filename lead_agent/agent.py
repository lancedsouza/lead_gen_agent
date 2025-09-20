from langchain_ollama import ChatOllama
from langchain.prompts import ChatPromptTemplate

def get_lead_agent():
    llm = ChatOllama(
        model="phi",
        base_url="http://host.docker.internal:11434"
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", 
         "You are a helpful lead generation agent. Ask the user for their name, email, phone number, and what service they are interested in."),
        ("human", "{input}")
    ])

    chain = prompt | llm
    return chain
