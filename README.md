# Customer Support AI Agent

An AI-powered customer support agent for handling e-commerce customer queries using LLMs, RAG, database tools, and LangGraph.

## Tech Stack

- **LLM:** Groq (GPT-OSS-20B)
- **Agent Framework:** LangChain, LangGraph
- **Backend:** FastAPI
- **Frontend:** Streamlit
- **Database:** Neon PostgreSQL
- **Vector Database:** Pinecone
- **Embeddings:** OpenAI text-embedding-3-small
- **Language:** Python
## Architecture

```mermaid
flowchart TD
    A["Customer"] --> B["Streamlit Frontend"]
    B --> C["FastAPI Backend"]
    C --> D["LangGraph Agent"]
    D --> E["Load Customer Context"]
    E --> F{"Customer Identified?"}
    F -->|No| G["END"]
    F -->|Yes| H["Assistant Node"]
    H --> I{"Tool Calls?"}
    I -->|No| J["Final Response"]
    I -->|Yes| K["ToolNode"]
    K --> L["Database Tools"]
    K --> M["RAG Retrieval"]
    L --> N[("Neon PostgreSQL")]
    M --> O[("Pinecone")]
    N --> K
    O --> K
    K --> H
    J --> P["Return Response"]
    P --> B
```



## Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
DATABASE_URL=your_neon_database_url
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=your_index_name
BACKEND_API_URL=http://127.0.0.1:8000--your api url 
```

## Run Locally

**1. Clone the repository**

```bash
git clone https://github.com/USERNAME/REPOSITORY.git
cd REPOSITORY
```

**2. Create and activate virtual environment**

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Start FastAPI backend**

```bash
uvicorn backend.main:app --reload
```

**5. Start Streamlit frontend**

Open another terminal:

```bash
streamlit run frontend/app.py
```

## Application Screenshots

![Chat Interface](screenshots/SC_1.png)

![Order Details](screenshots/SC_2.png)

![Order Details](screenshots/SC_3.png)
