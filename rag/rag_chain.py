from langchain.prompts import ChatPromptTemplate
from langchain.schema.output_parser import StrOutputParser
from langchain_openai import AzureChatOpenAI
from utils.config import load_settings
from rag.retriever import get_retriever

def build_chain():
    cfg = load_settings()

    retriever = get_retriever()

    llm = AzureChatOpenAI(
        azure_endpoint=cfg["azure"]["endpoint"],
        api_key=cfg["azure"]["api_key"],
        api_version=cfg["azure"]["api_version"],
        deployment_name=cfg["azure"]["deployment"],
        temperature=0.1,
    )

    prompt = ChatPromptTemplate.from_template(
        "You are a biodiversity assistant.\n"
        "Answer using ONLY the context. If unsure, say you don't know.\n\n"
        "Context:\n{context}\n\nQuestion:\n{question}"
    )

    def format_docs(docs):
        # Include snippet + selective metadata
        lines = []
        for d in docs:
            md = d.metadata
            header = f"[{md.get('scientificName','?')}] {md.get('country','')}, {md.get('eventDate','')}"
            lines.append(header + "\n" + d.page_content)
        return "\n\n---\n\n".join(lines)

    chain = (
        {"context": retriever | format_docs, "question": lambda x: x["question"]}
        | prompt
        | llm
        | StrOutputParser()
    )
    return chain