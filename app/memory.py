
# ============================================
# QORVETHYN - LOCAL MEMORY SYSTEM
# ============================================

# SQLite is included with Python.
# It allows us to store information locally.
import sqlite3

# Import the main project directory.
from config import DATA_DIR


# ============================================
# 1. DATABASE CONFIGURATION
# ============================================

# Location of Qorvethyn's memory database.
DATABASE_PATH = DATA_DIR / "qorvethyn_memory.db"


# ============================================
# 2. DATABASE CONNECTION
# ============================================

def get_connection():
    """
    Opens a connection to the memory database.
    Creates the data folder if it does not exist.
    """

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)

    # Allows us to access results using column names.
    connection.row_factory = sqlite3.Row

    return connection


# ============================================
# 3. INITIALISE THE DATABASE
# ============================================

def initialise_database():
    """
    Creates the memories table if it does not exist.
    Existing memories are preserved.
    """

    connection = get_connection()

    try:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS memories (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                memory TEXT NOT NULL,

                category TEXT DEFAULT 'general',

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

            )
        """)

        connection.commit()

    finally:
        connection.close()


# ============================================
# 4. SAVE A MEMORY
# ============================================

def save_memory(memory: str, category: str = "general"):
    """
    Saves a new memory.

    Checks whether the same memory already exists
    in the same category before saving it.
    """

    # Prevent empty information from being saved.
    if not memory or not memory.strip():
        return False

    memory = memory.strip()
    category = category.strip() or "general"

    connection = get_connection()

    try:

        # Check whether this memory already exists.
        existing = connection.execute(
            """
            SELECT id FROM memories
            WHERE LOWER(memory) = LOWER(?)
            AND LOWER(category) = LOWER(?)
            """,
            (memory, category)
        ).fetchone()

        # Do not save an identical duplicate.
        if existing:
            return False

        # Save the new memory.
        connection.execute(
            """
            INSERT INTO memories (memory, category)
            VALUES (?, ?)
            """,
            (memory, category)
        )

        connection.commit()

        return True

    finally:
        connection.close()


# ============================================
# 5. RETRIEVE ALL MEMORIES
# ============================================

def get_all_memories():
    """
    Retrieves all stored memories.
    Newest memories appear first.
    """

    connection = get_connection()

    try:

        memories = connection.execute(
            """
            SELECT * FROM memories
            ORDER BY created_at DESC, id DESC
            """
        ).fetchall()

        return [dict(memory) for memory in memories]

    finally:
        connection.close()


# ============================================
# 6. SEARCH MEMORIES
# ============================================

def search_memories(search_term: str):
    """
    Searches the database for matching memories.
    """

    if not search_term or not search_term.strip():
        return []

    connection = get_connection()

    try:

        # The percentage symbols allow partial matches.
        search_pattern = f"%{search_term.strip()}%"

        results = connection.execute(
            """
            SELECT * FROM memories
            WHERE memory LIKE ?
            ORDER BY created_at DESC, id DESC
            """,
            (search_pattern,)
        ).fetchall()

        return [dict(memory) for memory in results]

    finally:
        connection.close()


# ============================================
# 7. UPDATE A MEMORY
# ============================================

def update_memory(memory_id: int, new_memory: str):
    """
    Updates an existing memory using its database ID.
    """

    if not new_memory or not new_memory.strip():
        return False

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            UPDATE memories
            SET memory = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (new_memory.strip(), memory_id)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


# ============================================
# 8. DELETE A MEMORY
# ============================================

def delete_memory(memory_id: int):
    """
    Deletes a memory using its database ID.
    """

    connection = get_connection()

    try:

        cursor = connection.execute(
            "DELETE FROM memories WHERE id = ?",
            (memory_id,)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


# ============================================
# 9. FORMAT MEMORIES FOR GEMINI
# ============================================

def get_memory_context():
    """
    Retrieves saved memories and formats them
    into text that can be provided to Gemini.
    """

    memories = get_all_memories()

    if not memories:
        return ""

    context = "INFORMATION STORED IN QORVETHYN'S MEMORY:\n"

    for memory in memories:

        context += (
            f"- [{memory['category']}] "
            f"{memory['memory']}\n"
        )

    return context


# ============================================
# 10. MODULE TEST
# ============================================

if __name__ == "__main__":

    print("Initialising Qorvethyn memory system...")

    # Prepare the database.
    initialise_database()

    print("Memory database initialised.")

    # Display all existing memories.
    print("\nStored memories:")

    for memory in get_all_memories():

        print(
            f"ID: {memory['id']} | "
            f"Category: {memory['category']} | "
            f"Memory: {memory['memory']}"
        )

    # Display the formatted memory context.
    print("\nFormatted AI memory context:")
    print(get_memory_context())

    print("\nMemory system test completed.")
