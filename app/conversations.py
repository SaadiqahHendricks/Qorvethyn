
# ============================================
# QORVETHYN - CONVERSATION DATABASE
# ============================================

import sqlite3

from config import DATA_DIR


# ============================================
# 1. DATABASE CONFIGURATION
# ============================================

DATABASE_PATH = DATA_DIR / "qorvethyn_conversations.db"


# ============================================
# 2. DATABASE CONNECTION
# ============================================

def get_connection():

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# ============================================
# 3. INITIALISE THE DATABASE
# ============================================

def initialise_database():
    """
    Creates the conversation, message and pending
    memory approval tables.

    Existing data is preserved.
    """

    connection = get_connection()

    try:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL DEFAULT 'New conversation',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
            )
        """)

        # Store pending memory requests permanently.
        connection.execute("""
            CREATE TABLE IF NOT EXISTS pending_memory_approvals (
                conversation_id INTEGER PRIMARY KEY,
                memory TEXT NOT NULL,
                category TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
            )
        """)

        connection.commit()

    finally:

        connection.close()


# ============================================
# 4. CREATE A CONVERSATION
# ============================================

def create_conversation(title="New conversation"):

    if not isinstance(title, str) or not title.strip():
        title = "New conversation"

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            INSERT INTO conversations (title)
            VALUES (?)
            """,
            (title.strip(),)
        )

        connection.commit()

        return cursor.lastrowid

    finally:

        connection.close()


# ============================================
# 5. RETRIEVE ALL CONVERSATIONS
# ============================================

def get_all_conversations():

    connection = get_connection()

    try:

        conversations = connection.execute(
            """
            SELECT *
            FROM conversations
            ORDER BY updated_at DESC, id DESC
            """
        ).fetchall()

        return [dict(conversation) for conversation in conversations]

    finally:

        connection.close()


# ============================================
# 6. RETRIEVE ONE CONVERSATION
# ============================================

def get_conversation(conversation_id):

    connection = get_connection()

    try:

        conversation = connection.execute(
            """
            SELECT *
            FROM conversations
            WHERE id = ?
            """,
            (conversation_id,)
        ).fetchone()

        return dict(conversation) if conversation else None

    finally:

        connection.close()


# ============================================
# 7. SAVE A MESSAGE
# ============================================

def add_message(conversation_id, role, content):

    if role not in {"user", "assistant"}:
        return False

    if not isinstance(content, str) or not content.strip():
        return False

    connection = get_connection()

    try:

        conversation = connection.execute(
            """
            SELECT id
            FROM conversations
            WHERE id = ?
            """,
            (conversation_id,)
        ).fetchone()

        if not conversation:
            return False

        connection.execute(
            """
            INSERT INTO messages (
                conversation_id,
                role,
                content
            )
            VALUES (?, ?, ?)
            """,
            (conversation_id, role, content)
        )

        connection.execute(
            """
            UPDATE conversations
            SET updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (conversation_id,)
        )

        connection.commit()

        return True

    finally:

        connection.close()


# ============================================
# 8. RETRIEVE CONVERSATION MESSAGES
# ============================================

def get_messages(conversation_id):

    connection = get_connection()

    try:

        messages = connection.execute(
            """
            SELECT *
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
            """,
            (conversation_id,)
        ).fetchall()

        return [dict(message) for message in messages]

    finally:

        connection.close()


# ============================================
# 9. RENAME A CONVERSATION
# ============================================

def rename_conversation(conversation_id, new_title):

    if not isinstance(new_title, str) or not new_title.strip():
        return False

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            UPDATE conversations
            SET title = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (new_title.strip(), conversation_id)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:

        connection.close()


# ============================================
# 10. DELETE A CONVERSATION
# ============================================

def delete_conversation(conversation_id):

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            DELETE FROM conversations
            WHERE id = ?
            """,
            (conversation_id,)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:

        connection.close()


# ============================================
# 11. SAVE A PENDING MEMORY APPROVAL
# ============================================

def save_pending_memory(conversation_id, memory, category):
    """
    Stores a memory request until the user approves
    or declines it.

    SQLite keeps it available after Flask restarts.
    """

    if not isinstance(memory, str) or not memory.strip():
        return False

    connection = get_connection()

    try:

        connection.execute(
            """
            INSERT OR REPLACE INTO pending_memory_approvals (
                conversation_id,
                memory,
                category
            )
            VALUES (?, ?, ?)
            """,
            (conversation_id, memory.strip(), category)
        )

        connection.commit()

        return True

    finally:

        connection.close()


# ============================================
# 12. RETRIEVE A PENDING MEMORY APPROVAL
# ============================================

def get_pending_memory(conversation_id):

    connection = get_connection()

    try:

        result = connection.execute(
            """
            SELECT memory, category
            FROM pending_memory_approvals
            WHERE conversation_id = ?
            """,
            (conversation_id,)
        ).fetchone()

        return dict(result) if result else None

    finally:

        connection.close()


# ============================================
# 13. DELETE A PENDING MEMORY APPROVAL
# ============================================

def delete_pending_memory(conversation_id):

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            DELETE FROM pending_memory_approvals
            WHERE conversation_id = ?
            """,
            (conversation_id,)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:

        connection.close()


# ============================================
# 14. MODULE TEST
# ============================================

if __name__ == "__main__":

    print("Initialising Qorvethyn conversation database...")

    initialise_database()

    print("Conversation database initialised.")

    print("Existing conversations:")

    for conversation in get_all_conversations():

        print(
            f"ID: {conversation['id']} | "
            f"Title: {conversation['title']}"
        )

    print("\nDatabase is ready.")
