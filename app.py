from rag.rag_chain import build_chain

def main():
    chain = build_chain()
    print("RAG ready. Type a species question (or 'exit'):")
    while True:
        q = input("\nQuery: ").strip()
        if not q or q.lower() in {"exit", "quit"}:
            break
        resp = chain.invoke({"question": q})
        print("\nAnswer:\n", resp)

if __name__ == "__main__":
    main()