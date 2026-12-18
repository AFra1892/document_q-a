# document_q-a
## Database schema

```mermaid
erDiagram
    USERS ||--o{ DOCUMENTS : owns
    DOCUMENTS ||--o{ CHUNKS : contains

    USERS {
        int id PK
        string email UK
        string hashed_password
        datetime created_at
    }
    DOCUMENTS {
        int id PK
        int owner_id FK
        string title
        string filename "nullable"
        string status "pending by default"
        text error_message "nullable"
        datetime created_at
    }
    CHUNKS {
        int id PK
        int document_id FK
        int chunk_index "unique with document_id"
        text content
        int page_number "nullable"
        datetime created_at
    }
```

## Migrations

    alembic upgrade head        # apply all migrations
    alembic downgrade -1        # undo the last one
    alembic revision --autogenerate -m "message"