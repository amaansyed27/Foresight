# Overall Foresight Architecture

```mermaid
graph TB
    subgraph "User Interface"
        UI["🎨 Streamlit Web App<br/>Mode Selection & Query Input"]
    end
    
    subgraph "Application Layer"
        AM["🎯 App Modes Controller<br/>Route queries to appropriate handlers"]
        MI["📊 Market Intelligence Handler"]
        CS["🚨 Crisis Simulation Handler"]  
        LI["⚖️ Legal Inquiry Handler"]
    end
    
    subgraph "AI Services"
        GEM["🤖 Google Gemini 2.5 Flash<br/>LLM with Search Grounding"]
        EMB["🔍 Text Embedding Service<br/>Document Vectorization"]
    end
    
    subgraph "Data Services"
        FINN["📈 Finnhub API<br/>Real-time Financial Data"]
        CHROMA["🗄️ ChromaDB Vector Database<br/>Document Embeddings & Search"]
        PDF["📄 Legal Documents<br/>Indian Penal Code PDF"]
    end
    
    subgraph "External APIs"
        GSEARCH["🌐 Google Search<br/>Real-time Web Information"]
        STOCK["📊 Stock Market APIs<br/>Live Financial Feeds"]
    end
    
    UI --> AM
    AM --> MI
    AM --> CS
    AM --> LI
    
    MI --> GEM
    MI --> FINN
    CS --> GEM
    LI --> GEM
    LI --> CHROMA
    
    GEM --> GSEARCH
    FINN --> STOCK
    CHROMA --> PDF
    CHROMA --> EMB
    
    style UI fill:#e1f5fe
    style GEM fill:#f3e5f5
    style CHROMA fill:#e8f5e8
    style FINN fill:#fff3e0
```
