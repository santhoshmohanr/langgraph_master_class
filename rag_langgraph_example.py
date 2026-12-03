from typing import TypedDict, Literal, List
from langgraph.graph import StateGraph, START, END
from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

load_dotenv()


documents = [
    Document(
        page_content=(
            'Python is a high-level, interpreted programming language known '
            'for its clean, readable syntax. It was created by Guido van Rossum '
            'and first released in 1991.'
        ),
        metadata={'source': 'python_basics.txt', 'topic': 'history'},
    ),
    Document(
        page_content=(
            'Python lists are ordered, mutable collections. You create one with '
            'square brackets: my_list = [1, 2, 3]. Use append() to add items '
            'and len() to get the length.'
        ),
        metadata={'source': 'python_basics.txt', 'topic': 'data_structures'},
    ),
    Document(
        page_content=(
            "Dictionaries in Python store key-value pairs: "
            "my_dict = {'name': 'Alice', 'age': 30}. "
            "Access values with my_dict['name']. Dictionaries are unordered "
            "and keys must be unique."
        ),
        metadata={'source': 'python_basics.txt', 'topic': 'data_structures'},
    ),
    Document(
        page_content=(
            "Python functions are defined with the 'def' keyword. Example: "
            "def greet(name): return 'Hello, ' + name. "
            'Functions can have default arguments and return multiple values.'
        ),
        metadata={'source': 'python_basics.txt', 'topic': 'functions'},
    ),
    Document(
        page_content=(
            "pip is Python's package installer. Use 'pip install ' "
            "to install a library and 'pip list' to see installed packages. "
            'Virtual environments (venv) isolate dependencies per project.'
        ),
        metadata={'source': 'python_basics.txt', 'topic': 'tooling'},
    ),
]

embeddings = OpenAIEmbeddings()

vector_store = InMemoryVectorStore(embedding=embeddings)
vector_store.add_documents(documents)

class RAGState(TypedDict):
    question: str
    documents: List[Document]
    answer: str

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

def retrieve(state: RAGState) -> dict:
    'Retrieve the top-3 documents most relevant to the questions'
    print(f"[retrieve] Searching for: {state['question']}")
    docs = vector_store.similarity_search(state["question"], k = 3)
    return {"documents": docs}


RAG_PROMPT = ChatPromptTemplate.from_messages([
    ('system',
    'you are a helpful assistant. Use only the context below to answer the question'
    'If the context doesnot contain enough information, say I don\'t know.'
    ),
    ('human',
     'Context:\n{context}\n\nQuestion: {question} \n\n Answer'
    )
])

def generate(state: RAGState) -> dict:
    'Generate an answer using the retrieved documents.'
    context = '\n\n'.join(doc.page_content for doc in state["documents"])

    chain = RAG_PROMPT | llm | StrOutputParser()
    answer = chain.invoke({'context': context, 'question': state['question']})
    print(f'[generate] Answer: {answer[:120]}...')
    return {'answer': answer}

builder = StateGraph(RAGState)

builder.add_node('retrieve', retrieve)
builder.add_node('generate', generate)

builder.add_edge(START, 'retrieve')
builder.add_edge('retrieve', 'generate')
builder.add_edge('generate', END)

basic_rag = builder.compile()

result = basic_rag.invoke({"question": "what are python dictionaries?"})

print('\n' + "="*60)
print('Question: ', result['question'])
print('\n' + "="*60)
print('ANSWER:')
print(result['answer'])
print('\n' + "="*60)