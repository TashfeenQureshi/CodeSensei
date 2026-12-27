# CodeSensei Diagrams

Written in Mermaid. GitHub renders them in this file; paste a block into
https://mermaid.live to export a PNG for the report.

## 1. Use case diagram

```mermaid
flowchart LR
    U([Beginner programmer])
    G([Gemini API])
    H([GitHub API])
    subgraph CodeSensei
        UC1((Write or paste Python code))
        UC2((Import file from GitHub))
        UC3((Review code))
        UC4((View score and metrics))
        UC5((Generate pytest tests))
        UC6((Browse review history))
        UC7((Compare two reviews))
    end
    U --> UC1
    U --> UC2
    U --> UC3
    U --> UC4
    U --> UC5
    U --> UC6
    U --> UC7
    UC2 -.-> H
    UC3 -.-> G
    UC5 -.-> G
```

## 2. System architecture

```mermaid
flowchart TB
    subgraph Browser
        UI[React app: Monaco editor, review, tests, history and compare panels]
    end
    subgraph Backend[FastAPI backend]
        API[API routers: review, tests, github, history]
        RS[Review service: prompt, parser, metrics, score]
        TS[Test generator service]
        CMP[Comparison service]
        GHC[GitHub client]
        PROV[AI provider adapter]
        REPO[Repository]
    end
    DB[(SQLite file)]
    GEM[Gemini API]
    GH[GitHub REST API]
    MOCK[Mock provider]
    UI -->|HTTP JSON| API
    API --> RS
    API --> TS
    API --> CMP
    API --> GHC
    RS --> PROV
    TS --> PROV
    PROV -->|AI_PROVIDER=gemini| GEM
    PROV -->|AI_PROVIDER=mock| MOCK
    GHC --> GH
    API --> REPO
    CMP --> REPO
    REPO --> DB
```

## 3. Data flow: reviewing code

```mermaid
sequenceDiagram
    actor User
    participant UI as React app
    participant API as FastAPI /api/review
    participant SVC as Review service
    participant AI as AI provider
    participant DB as SQLite
    User->>UI: Click Review code
    UI->>API: POST code and source label
    API->>SVC: review_code
    SVC->>AI: generate(prompt with numbered lines)
    AI-->>SVC: raw JSON text
    SVC->>SVC: validate JSON, drop invalid line numbers
    SVC->>SVC: compute metrics and score
    SVC-->>API: review response
    API->>DB: save review with provider name
    API-->>UI: findings, metrics, score, review_id
    UI-->>User: Show findings and score
```

## 4. Database (ER diagram)

```mermaid
erDiagram
    REVIEWS {
        integer id PK
        text created_at
        text source
        text provider
        text code
        text summary
        integer score
        text findings_json
        text metrics_json
    }
```

Findings and metrics are stored as JSON text inside each review row, so one
table is enough for history and comparison.
