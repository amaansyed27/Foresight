# Market Intelligence Architecture

```mermaid
graph TB
    subgraph "User Input"
        Q1["💬 User Query<br/>Analyze Tesla's stock performance"]
    end
    
    subgraph "Query Processing"
        PARSE["🔍 Symbol Extraction<br/>Extract TSLA from query"]
        ENRICH["📝 Query Enhancement<br/>Add context & financial keywords"]
    end
    
    subgraph "Data Acquisition"
        FINN["📈 Finnhub API Client<br/>Real-time Stock Data"]
        NEWS["📰 Market News API<br/>Latest Financial News"]
    end
    
    subgraph "AI Analysis"
        PROMPT["📋 Prompt Construction<br/>Combine query + financial data"]
        GEM["🤖 Gemini 2.5 Flash<br/>Market Analysis with Search Grounding"]
        SEARCH["🌐 Google Search Integration<br/>Real-time Market Information"]
    end
    
    subgraph "Data Processing"
        QUOTE["💰 Stock Quote Data<br/>Price, Volume, Change"]
        PROFILE["🏢 Company Profile<br/>Industry, Market Cap, Metrics"]
        TRENDS["📊 Market Trends<br/>Technical Analysis Data"]
    end
    
    subgraph "Response Generation"
        ANALYSIS["📈 Market Analysis<br/>AI-powered insights"]
        VISUAL["📊 Data Visualization<br/>Charts and metrics"]
        RECOMMEND["💡 Strategic Recommendations<br/>Actionable insights"]
    end
    
    Q1 --> PARSE
    PARSE --> ENRICH
    ENRICH --> FINN
    ENRICH --> NEWS
    
    FINN --> QUOTE
    FINN --> PROFILE
    FINN --> TRENDS
    
    QUOTE --> PROMPT
    PROFILE --> PROMPT
    TRENDS --> PROMPT
    NEWS --> PROMPT
    
    PROMPT --> GEM
    GEM --> SEARCH
    GEM --> ANALYSIS
    
    ANALYSIS --> VISUAL
    ANALYSIS --> RECOMMEND
    
    style Q1 fill:#e3f2fd
    style GEM fill:#f3e5f5
    style FINN fill:#fff3e0
    style ANALYSIS fill:#e8f5e8
```
