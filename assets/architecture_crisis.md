# Crisis Simulation Architecture

```mermaid
graph TB
    subgraph "Crisis Input"
        Q2["🚨 Crisis Scenario<br/>Data breach at healthcare firm<br/>Apollo hospitals patient data leaked"]
    end
    
    subgraph "Scenario Analysis"
        PARSE2["🔍 Crisis Classification<br/>Industry: Healthcare<br/>Type: Data Breach"]
        CONTEXT["📋 Scenario Context<br/>Preserve full user scenario"]
    end
    
    subgraph "AI Crisis Engine"
        PROMPT2["📝 Crisis Prompt Construction<br/>Specific scenario + framework"]
        GEM2["🤖 Gemini 2.5 Flash<br/>Crisis Management with Grounding"]
        HIST["📚 Historical Cases<br/>Search for similar crises"]
    end
    
    subgraph "Crisis Framework"
        IMMEDIATE["⚡ Immediate Response<br/>24-48 hour action plan"]
        STAKEHOLDER["👥 Stakeholder Management<br/>Key parties & communication"]
        LEGAL["⚖️ Legal & Regulatory<br/>Compliance requirements"]
        RECOVERY["🔄 Recovery Planning<br/>Long-term trust rebuilding"]
    end
    
    subgraph "Response Strategy"
        COMMS["📢 Communication Strategy<br/>Internal & external messaging"]
        OPERATIONS["🏢 Operational Response<br/>Business continuity measures"]
        LESSONS["📖 Historical Lessons<br/>Best practices from similar cases"]
    end
    
    Q2 --> PARSE2
    Q2 --> CONTEXT
    PARSE2 --> PROMPT2
    CONTEXT --> PROMPT2
    
    PROMPT2 --> GEM2
    GEM2 --> HIST
    
    GEM2 --> IMMEDIATE
    GEM2 --> STAKEHOLDER
    GEM2 --> LEGAL
    GEM2 --> RECOVERY
    
    IMMEDIATE --> COMMS
    STAKEHOLDER --> COMMS
    LEGAL --> OPERATIONS
    RECOVERY --> OPERATIONS
    HIST --> LESSONS
    
    style Q2 fill:#ffebee
    style GEM2 fill:#f3e5f5
    style IMMEDIATE fill:#fff3e0
    style COMMS fill:#e8f5e8
```
