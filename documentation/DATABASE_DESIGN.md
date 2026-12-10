# DATABASE DESIGN (`database/`)

Relational schema implemented with **SQLAlchemy 2.x** and versioned via **Alembic** migrations.
Compatible with **PostgreSQL 16** (production) and **SQLite** (local/CI tests).

## Entity Relationship Diagram
```mermaid
erDiagram
  accounts ||--o{ wallet_transactions : has
  accounts ||--o{ entitlements : owns
  accounts ||--o{ payment_orders : submits
  accounts ||--o{ job_records : runs
  payment_orders }o--o| activation_codes : generates
  admin_users ||--o{ audit_logs : writes
```

## Core Tables
1. **`accounts`**: `id`, `account_code` (unique `M.AdelXXXXXX`), `diamonds` (default 5), `locale`, `theme`, `dark_mode`, `created_at`.
2. **`entitlements`**: `id`, `account_id` (FK), `item_id`, `remaining_uses` (int >= 0), `source` (`code` | `order`), `updated_at`. Unique constraint on `(account_id, item_id)`.
3. **`wallet_transactions`**: `id`, `account_id` (FK), `delta`, `reason`, `reference_id`, `created_at`.
4. **`activation_codes`**: `id`, `code` (unique uppercase), `items_json`, `max_uses`, `used_count`, `is_active`, `created_by`, `created_at`.
5. **`code_redemptions`**: `id`, `code_id` (FK), `account_id` (FK), `redeemed_at`. Unique constraint on `(code_id, account_id)` to prevent double redemption.
6. **`payment_orders`**: `id`, `order_id` (unique), `idempotency_key` (unique), `account_id` (FK), `sender_phone`, `package_title`, `items_json`, `amount_egp` (server-calculated), `screenshot_path`, `status` (`pending` | `approved` | `rejected`), `review_note`, `reviewed_by`, `created_at`, `reviewed_at`.
7. **`job_records`**: `id`, `job_id` (unique), `account_id` (FK), `course_key`, `label`, `mode` (`free` | `unlocked` | `demo`), `status`, `progress_pct`, `steps_json`, `events_json`, `created_at`, `finished_at`.
8. **`admin_users`**: `id`, `username` (unique), `password_hash` (PBKDF2-HMAC-SHA256 + salt), `role`, `is_active`, `created_at`.
9. **`audit_logs`**: `id`, `actor`, `action`, `target_type`, `target_id`, `details_json`, `created_at`.
