# Legal Inquiry RAG Architecture

```mermaid
graph TB
    subgraph "Legal Query"
        Q3["⚖️ Legal Question<br/>What are penalties for<br/>data privacy violations under Indian law?"]
    end
    
    subgraph "Document Processing Pipeline"
        PDF["📄 IPC PDF Document<br/>Indian Penal Code Source"]
        CHUNK["✂️ AI-Powered Chunking<br/>Intelligent document segmentation"]
        EMBED["🔢 Text Embeddings<br/>Vector representations"]
        STORE["🗄️ ChromaDB Storage<br/>Vector database persistence"]
    end
    
    subgraph "RAG Retrieval System"
        QEMBED["🔍 Query Embedding<br/>Convert question to vector"]
        SEARCH["🎯 Semantic Search<br/>Find relevant document chunks"]
        RANK["📊 Relevance Ranking<br/>Score and sort results"]
        CONTEXT["📚 Context Assembly<br/>Combine top chunks"]
    end
    
    subgraph "AI Legal Analysis"
        PROMPT3["📝 Legal Prompt<br/>Query + retrieved context + legal framework"]
        GEM3["🤖 Gemini 2.5 Flash<br/>Legal analysis with grounding"]
        VALIDATE["✅ Legal Validation<br/>Cross-reference with web sources"]
    end
    
    subgraph "Legal Response"
        PROVISIONS["📜 Relevant Provisions<br/>Specific IPC sections"]
        PENALTIES["⚖️ Legal Penalties<br/>Punishments & consequences"]
        RELATED["🔗 Related Sections<br/>Cross-references"]
        CITATIONS["📚 Citations<br/>Source references"]
    end
    
    PDF --> CHUNK
    CHUNK --> EMBED
    EMBED --> STORE
    
    Q3 --> QEMBED
    QEMBED --> SEARCH
    SEARCH --> STORE
    STORE --> RANK
    RANK --> CONTEXT
    
    CONTEXT --> PROMPT3
    Q3 --> PROMPT3
    PROMPT3 --> GEM3
    GEM3 --> VALIDATE
    
    GEM3 --> PROVISIONS
    GEM3 --> PENALTIES
    GEM3 --> RELATED
    VALIDATE --> CITATIONS
    
    style Q3 fill:#f3e5f5
    style STORE fill:#e8f5e8
    style GEM3 fill:#fff3e0
    style PROVISIONS fill:#e1f5fe
```
