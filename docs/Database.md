# MedIntel AI CRM - Database Design

This document details the schema of the PostgreSQL database, managed by SQLAlchemy and Alembic.

## Entity Relationship Diagram

```mermaid
erDiagram
    USERS {
        UUID id PK
        VARCHAR username
        VARCHAR email
        VARCHAR hashed_password
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
    HCPS {
        UUID id PK
        VARCHAR name
        VARCHAR specialty
        VARCHAR email
        VARCHAR phone
        VARCHAR hospital
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
    INTERACTIONS {
        UUID id PK
        UUID user_id FK
        UUID hcp_id FK
        DATE date
        TIME time
        VARCHAR sentiment
        TEXT outcomes
        TEXT notes
        TIMESTAMP created_at
        TIMESTAMP updated_at
    }
    INTERACTION_PRODUCTS {
        UUID interaction_id FK
        VARCHAR product
    }
    INTERACTION_TOPICS {
        UUID interaction_id FK
        VARCHAR topic
    }
    INTERACTION_FOLLOW_UPS {
        UUID id PK
        UUID interaction_id FK
        TEXT task
        DATE due_date
        BOOLEAN completed
    }

    USERS ||--o{ INTERACTIONS : logs
    HCPS ||--o{ INTERACTIONS : participates
    INTERACTIONS ||--o{ INTERACTION_PRODUCTS : discusses
    INTERACTIONS ||--o{ INTERACTION_TOPICS : covers
    INTERACTIONS ||--o{ INTERACTION_FOLLOW_UPS : schedules
```

## Tables & Columns

### 1. `users`
- `id`: UUID (Primary Key)
- `username`: VARCHAR(100), Unique, Indexed
- `email`: VARCHAR(255), Unique, Indexed
- `hashed_password`: VARCHAR(255)
- `created_at`: TIMESTAMP WITH TIME ZONE
- `updated_at`: TIMESTAMP WITH TIME ZONE

### 2. `hcps` (Healthcare Professionals)
- `id`: UUID (Primary Key)
- `name`: VARCHAR(200), Indexed
- `specialty`: VARCHAR(150), Indexed
- `email`: VARCHAR(255), Unique
- `phone`: VARCHAR(50)
- `hospital`: VARCHAR(200)
- `created_at`: TIMESTAMP WITH TIME ZONE
- `updated_at`: TIMESTAMP WITH TIME ZONE

### 3. `interactions`
- `id`: UUID (Primary Key)
- `user_id`: UUID (Foreign Key to `users.id`)
- `hcp_id`: UUID (Foreign Key to `hcps.id`)
- `date`: DATE (Date of interaction)
- `time`: TIME (Time of interaction)
- `sentiment`: VARCHAR(50) (Positive, Neutral, Negative)
- `samples_distributed`: JSONB (List of samples and quantities)
- `materials_shared`: JSONB (List of materials shared)
- `outcomes`: TEXT
- `notes`: TEXT
- `created_at`: TIMESTAMP WITH TIME ZONE
- `updated_at`: TIMESTAMP WITH TIME ZONE

### 4. `interaction_products`
- `interaction_id`: UUID (Foreign Key to `interactions.id`, Composite Primary Key)
- `product`: VARCHAR(100) (Composite Primary Key)

### 5. `interaction_topics`
- `interaction_id`: UUID (Foreign Key to `interactions.id`, Composite Primary Key)
- `topic`: VARCHAR(100) (Composite Primary Key)

### 6. `interaction_follow_ups`
- `id`: UUID (Primary Key)
- `interaction_id`: UUID (Foreign Key to `interactions.id`)
- `task`: TEXT
- `due_date`: DATE
- `completed`: BOOLEAN
- `created_at`: TIMESTAMP WITH TIME ZONE
- `updated_at`: TIMESTAMP WITH TIME ZONE
