# Authentication

Mentorise authentication has two layers:

1. `auth/service.py` validates signup input, hashes and verifies passwords,
   and reads or writes account records in PostgreSQL.
2. `components/authentication.py` renders the Streamlit forms and stores only
   `user_id` and `user_display_name` in the active Streamlit session.

Passwords are hashed with Argon2id through `argon2-cffi`. A plain-text
password is passed from the form directly to the authentication service for
verification or hashing; Mentorise never writes it to the database or its
explicit authentication session state.

All private Mentorise pages call `require_authentication()` before rendering
their content. Future materials and conversations queries should obtain the
current database identity with `get_current_user_id()` and always filter by
that value.

Logout removes the authentication session keys only. It does not delete the
user's database account or any future user-owned records.
