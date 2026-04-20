"""
Bazaar AI — Firebase / Firestore Initialization

Supports two credential modes:
  1. FIREBASE_SERVICE_ACCOUNT_JSON: local path to service-account JSON file
  2. FIREBASE_CREDENTIALS_BASE64: base64-encoded JSON (for Railway / CI)

If neither is set, Firestore is disabled and predictions are logged to stdout only.

Firestore fallback comment (swap to Supabase PostgreSQL):
  # from supabase import create_client, Client
  # SUPABASE_URL = os.getenv("SUPABASE_URL")
  # SUPABASE_KEY = os.getenv("SUPABASE_KEY")
  # supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
  # Replace all `db.collection(...)` calls with supabase.table(...).insert(...).execute()
"""

from __future__ import annotations

import base64
import json
import logging
import os

logger = logging.getLogger(__name__)

db = None  # Firestore client (None if credentials not provided)


def init_firestore():
    """Initialize Firebase Admin SDK and return a Firestore client, or None."""
    global db

    try:
        import firebase_admin
        from firebase_admin import credentials, firestore

        if firebase_admin._apps:
            db = firestore.client()
            return db

        cred_path = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON", "")
        cred_b64  = os.getenv("FIREBASE_CREDENTIALS_BASE64", "")

        if cred_path and os.path.exists(cred_path):
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
            db = firestore.client()
            logger.info("Firestore initialized via service account JSON file.")
        elif cred_b64:
            decoded    = base64.b64decode(cred_b64).decode("utf-8")
            cred_dict  = json.loads(decoded)
            cred       = credentials.Certificate(cred_dict)
            firebase_admin.initialize_app(cred)
            db = firestore.client()
            logger.info("Firestore initialized via base64 credentials.")
        else:
            logger.warning(
                "No Firebase credentials found. "
                "Set FIREBASE_SERVICE_ACCOUNT_JSON or FIREBASE_CREDENTIALS_BASE64. "
                "Predictions will not be persisted to Firestore."
            )
            db = None

    except Exception as exc:
        logger.error("Failed to initialize Firestore: %s", exc)
        db = None

    return db


# Initialize on import
init_firestore()
