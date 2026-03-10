# Rag_species: Biodiversity Intelligence System

An advanced Retrieval-Augmented Generation (RAG) platform built to query and analyze Global Biodiversity Information Facility (GBIF) data. This system transforms static species records into an interactive knowledge base using high-performance vector search and Large Language Models.

---

## 🧠 System Architecture

The project is designed with a modular architecture that separates data handling, vector logic, and LLM orchestration. This ensures scalability and allows for easy swapping of embedding models or vector databases.

### 1. The Knowledge Extraction Pipeline (Data Intake)

Before the RAG system can answer questions, it must ingest the species data. This is handled by a robust ingestion layer:

- **Streaming Logic**: Found in `utils/tsv_loader.py`, this module uses Python generators to process million-row datasets without exhausting RAM.
- **Auto-Detection**: The `filecheck.py` and loaders use heuristic sniffing to identify whether the input data is CSV or TSV, making the system data-agnostic for tabular biodiversity formats.

### 2. Semantic Representation (Embeddings)

- **Model**: We use `sentence-transformers/all-MiniLM-L6-v2` to map text to a 384-dimensional latent space.
- **Vectorization**: The `embeddings/embedder.py` handles the conversion of scientific descriptions into mathematical vectors. It includes professional-grade SSL handling to ensure it works within restrictive corporate network environments where certificate verification often fails.

### 3. The Neural Search Engine (Qdrant)

- **Storage**: Points are stored in **Qdrant**, a high-performance vector database.
- **MMR (Maximal Marginal Relevance)**: Unlike standard similarity search which might return 5 very similar rows, our retriever (`rag/retriever.py`) uses MMR. It recalibrates results to provide a **diverse** set of species records, ensuring the LLM sees a broader context of the biodiversity data.

### 4. Logic Orchestration (LangChain & Azure)

- **Chain Construction**: `rag/rag_chain.py` builds a LangChain expression (LCEL).
- **Contextual Prompting**: We use a strict system prompt that instructs the AI to act as a specialized "Biodiversity Assistant". It is hard-coded to grounded responses, meaning it will refuse to hallucinate if the retrieved data doesn't contain the answer.
- **Inference**: Powered by **Azure OpenAI (GPT-4o mini)** for fast, reliable, and secure reasoning.

---

## 📁 Technical Deep-Dive: Directory Structure

```text
Rag_species/
├── app.py              # Entry point: Manages the REPL (Read-Eval-Print Loop) for user interaction.
├── rag/                # The "Brain": Orchestrates the retrieval logic and LLM chain.
│   ├── retriever.py    # Configures MMR search parameters and vector store connection.
│   └── rag_chain.py    # Defines the prompt template and the sequence of data flow.
├── vectorstore/        # The "Memory": Direct interaction with the Qdrant client and schema management.
├── embeddings/         # The "Translator": Logic for turning human text into machine-readable vectors.
├── utils/              # The "Infrastructure": Configuration management and high-volume data loaders.
├── config/             # Environment-specific parameters (YAML).
└── data/               # Persistent storage for raw datasets (excluded from Git).
```

---

## 🛠 Strategic Implementation Details

### Corporate Environment Readiness

The project includes a `ssl._create_unverified_context` workaround. This is crucial for developers working behind corporate firewalls or proxies where standard Python HTTPS requests for model downloading often fail.

### Diverse Retrieval Strategy

We don't just find the "closest" matches. By setting `lambda_mult: 0.3` in the retriever, the system intentionally looks for documents that are relevant _but different_ from each other. This is particularly useful in biodiversity, where you might want to see different occurrences or subspecies rather than the same record five times.

### Memory Optimization

The `stream_table` utility ensures that even if you provide a 10GB species database, the system only loads 50,000 records at a time into memory during the upsert process.

---

## 🚀 Setup & Execution

### 1. Environment Preparation

```powershell
# Initialize environment
python -m venv venv
.\venv\Scripts\Activate
pip install -r requirements.txt
```

### 2. Configuration

Copy the `.env` template and fill in your Azure credentials.

```env
AZURE_OPENAI_API_KEY=xxxx
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=gpt-4o-mini
QDRANT_PATH=./qudrant_data
```

### 3. Usage

Run the main application to start the interactive species assistant:

```powershell
python app.py
```
