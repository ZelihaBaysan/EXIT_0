# EXIT_0 — Veritabanı İlişkisel Şeması (ERD)

Bu doküman, **EXIT_0** simülasyon sisteminin SQLite üzerinde çalışan ilişkisel veri modelini ve varlık ilişkilerini (Entity-Relationship Diagram) içerir.

```mermaid
erDiagram
    GAME_SESSION ||--o{ CHARACTER_STATE : has
    GAME_SESSION ||--o{ SESSION_ITEM : owns
    GAME_SESSION ||--o{ SESSION_EVIDENCE : discovered
    GAME_SESSION ||--o{ SESSION_FLAG : maintains
    GAME_SESSION ||--o{ DECISION_LOG : records
    GAME_SESSION }o--|| SCENE : "current_scene"

    SCENE ||--o{ CHOICE : contains
    CHOICE ||--o| CHOICE_CRITERIA : defines

    CHARACTER ||--o{ CHARACTER_STATE : tracks
    ITEM ||--o{ SESSION_ITEM : instances
    EVIDENCE ||--o{ SESSION_EVIDENCE : logs

    GAME_SESSION {
        string id PK
        string player_name
        string current_scene_id FK
        float health
        float stress
        float energy
        float resources
        float information
        float group_cohesion
        float zone_stability
        int time_remaining_minutes
        float risk_attitude_alpha
        string status
        string ending_id
        text bayes_posterior_json
        datetime created_at
        datetime updated_at
    }

    SCENE {
        string id PK
        int chapter
        string title
        string subtitle
        text narrative
        string speaker
        string zone
        string background_key
        string scene_type
        string decision_method
        boolean is_ending
        int order_hint
    }

    CHOICE {
        string id PK
        string scene_id FK
        string label
        text description
        string next_scene_id
        int order_index
        text conditions_json
        text effects_json
        text outcome_text
        boolean hidden_until_available
        text payoff_matrix_json
        text state_probabilities_json
    }

    CHOICE_CRITERIA {
        int id PK
        string choice_id FK
        float safety
        float information_gain
        float resource_preservation
        float group_cohesion
        float time_efficiency
        float threat_exposure
    }

    CRITERION {
        int id PK
        string code UK
        string name
        string criterion_type
        text description
    }

    CHARACTER {
        string id PK
        string code UK
        string name
        string role
        text description
    }

    CHARACTER_STATE {
        int id PK
        string session_id FK
        string character_id FK
        boolean alive
        float health
        float stress
        float trust
        boolean injured
        boolean separated
        float residual_risk
    }

    ITEM {
        string id PK
        string code UK
        string name
        text description
    }

    SESSION_ITEM {
        int id PK
        string session_id FK
        string item_id FK
        int quantity
    }

    EVIDENCE {
        string id PK
        string code UK
        string title
        text description
        text likelihoods_json
    }

    SESSION_EVIDENCE {
        int id PK
        string session_id FK
        string evidence_id FK
        string discovered_at_scene
        datetime created_at
    }

    DECISION_LOG {
        int id PK
        string session_id FK
        string scene_id
        string selected_choice_id
        string recommended_choice_id
        string method_used
        float selected_score
        float recommended_score
        float regret
        text ranking_json
        text explanation_json
        text state_before_json
        text state_after_json
        boolean followed_recommendation
        datetime created_at
    }

    SESSION_FLAG {
        int id PK
        string session_id FK
        string key
        string value
    }
```
