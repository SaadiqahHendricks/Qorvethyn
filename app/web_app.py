
# ============================================
# QORVETHYN - WEB APPLICATION
# ============================================

from flask import Flask, render_template, request, jsonify, Response

import re

from config import BASE_DIR
import gemini_client

# Document reading functionality.
from document_reader import extract_document


# Import existing memory database functions.
from memory import (
    get_all_memories,
    search_memories,
    save_memory,
    update_memory,
    delete_memory
)


# Import conversation database functions.
from conversations import (
    initialise_database as initialise_conversation_database,
    create_conversation,
    get_all_conversations,
    get_conversation,
    add_message,
    get_messages,
    rename_conversation,
    delete_conversation,
    delete_pending_memory
)


# ============================================
# 1. CREATE THE FLASK APPLICATION
# ============================================

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static")
)

# Maximum document upload size: 5 MB.
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024


# Prepare the conversation database.
initialise_conversation_database()


# ============================================
# 2. CONVERSATION SESSION MANAGEMENT
# ============================================

chat_sessions = {}

active_conversation_id = None


def get_chat_session(conversation_id):
    """
    Retrieves an existing Gemini session.

    If the session does not exist yet, saved messages
    are loaded from SQLite to restore the conversation.
    """

    conversation_id = str(conversation_id)

    if conversation_id in chat_sessions:
        return chat_sessions[conversation_id]

    history = get_messages(int(conversation_id))

    session = gemini_client.create_chat_session(
        history=history
    )

    chat_sessions[conversation_id] = session

    return session


# ============================================
# 3. MAIN WEBSITE PAGES
# ============================================

@app.route("/")
def home():

    return render_template("index.html")


@app.route("/memory")
def memory_page():

    return render_template("memory.html")


# ============================================
# 4. CREATE A NEW CONVERSATION
# ============================================

@app.route("/api/new-chat", methods=["POST"])
def new_chat():

    global active_conversation_id

    conversation_id = create_conversation()

    active_conversation_id = conversation_id

    return jsonify({
        "message": "A new conversation is ready.",
        "conversation_id": conversation_id
    })


# ============================================
# 5. RETRIEVE ALL CONVERSATIONS
# ============================================

@app.route("/api/conversations", methods=["GET"])
def list_conversations():

    conversations = get_all_conversations()

    return jsonify({
        "conversations": conversations
    })


# ============================================
# 6. OPEN AN EXISTING CONVERSATION
# ============================================

@app.route(
    "/api/conversations/<int:conversation_id>",
    methods=["GET"]
)
def open_conversation(conversation_id):

    global active_conversation_id

    conversation = get_conversation(conversation_id)

    if not conversation:

        return jsonify({
            "error": "Conversation could not be found."
        }), 404

    messages = get_messages(conversation_id)

    active_conversation_id = conversation_id

    return jsonify({
        "conversation": conversation,
        "messages": messages
    })


# ============================================
# 7. EXPORT A CONVERSATION
# ============================================

@app.route(
    "/api/conversations/<int:conversation_id>/export",
    methods=["GET"]
)
def export_conversation(conversation_id):
    """
    Exports a conversation as a downloadable text file.
    """

    conversation = get_conversation(conversation_id)

    if not conversation:

        return jsonify({
            "error": "Conversation could not be found."
        }), 404

    messages = get_messages(conversation_id)

    # Prepare the text file.
    export_content = []

    export_content.append("QORVETHYN - CONVERSATION EXPORT")
    export_content.append("=" * 45)
    export_content.append("")

    export_content.append(
        f"Title: {conversation['title']}"
    )

    export_content.append(
        f"Created: {conversation['created_at']}"
    )

    export_content.append(
        f"Last updated: {conversation['updated_at']}"
    )

    export_content.append("")
    export_content.append("=" * 45)
    export_content.append("")

    if not messages:

        export_content.append("This conversation is empty.")

    else:

        for message in messages:

            if message["role"] == "user":
                speaker = "YOU"
            else:
                speaker = "QORVETHYN"

            export_content.append(
                f"{speaker} ({message['created_at']})"
            )

            export_content.append("-" * 30)
            export_content.append(message["content"])
            export_content.append("")
            export_content.append("")

    file_content = "\n".join(export_content)

    # Create a safe filename from the conversation title.
    safe_title = re.sub(
        r"[^a-zA-Z0-9_-]+",
        "-",
        conversation["title"]
    ).strip("-")

    if not safe_title:
        safe_title = "conversation"

    filename = f"qorvethyn-{safe_title}.txt"

    return Response(
        file_content,
        mimetype="text/plain; charset=utf-8",
        headers={
            "Content-Disposition": (
                f'attachment; filename="{filename}"'
            )
        }
    )


# ============================================
# 8. RENAME A CONVERSATION
# ============================================

@app.route(
    "/api/conversations/<int:conversation_id>",
    methods=["PUT"]
)
def update_conversation_title(conversation_id):

    data = request.get_json(silent=True) or {}

    new_title = data.get("title", "")

    if not isinstance(new_title, str):

        return jsonify({
            "error": "Invalid conversation title."
        }), 400

    new_title = new_title.strip()

    if not new_title:

        return jsonify({
            "error": "Please enter a conversation title."
        }), 400

    if len(new_title) > 80:

        return jsonify({
            "error": "Conversation titles must be 80 characters or fewer."
        }), 400

    if not get_conversation(conversation_id):

        return jsonify({
            "error": "Conversation could not be found."
        }), 404

    updated = rename_conversation(
        conversation_id,
        new_title
    )

    if not updated:

        return jsonify({
            "error": "Could not update the conversation title."
        }), 500

    return jsonify({
        "message": "Conversation renamed successfully."
    })


# ============================================
# 9. DELETE A CONVERSATION
# ============================================

@app.route(
    "/api/conversations/<int:conversation_id>",
    methods=["DELETE"]
)
def remove_conversation(conversation_id):

    global active_conversation_id

    if not get_conversation(conversation_id):

        return jsonify({
            "error": "Conversation could not be found."
        }), 404

    deleted = delete_conversation(conversation_id)

    if not deleted:

        return jsonify({
            "error": "Could not delete the conversation."
        }), 500

    # Remove its Gemini session.
    chat_sessions.pop(str(conversation_id), None)

    # Remove its pending memory approval.
    delete_pending_memory(conversation_id)

    gemini_client.pending_memories.pop(
        str(conversation_id),
        None
    )

    if active_conversation_id == conversation_id:
        active_conversation_id = None

    return jsonify({
        "message": "Conversation deleted successfully."
    })


# ============================================
# 10. DOCUMENT UPLOAD API
# ============================================

@app.route("/api/upload", methods=["POST"])
def upload_document():
    """
    Receives and reads PDF, DOCX and TXT files.

    Documents are processed in memory.
    They are not permanently saved.
    """

    if "file" not in request.files:

        return jsonify({
            "error": "No document was selected."
        }), 400

    uploaded_file = request.files["file"]

    if not uploaded_file.filename:

        return jsonify({
            "error": "Please select a document."
        }), 400

    try:

        document = extract_document(uploaded_file)

        return jsonify({
            "message": "Document read successfully.",
            "filename": document["filename"],
            "text": document["text"]
        })

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except Exception as error:

        print("Document upload error:", error)

        return jsonify({
            "error": "Could not read this document."
        }), 500


# ============================================
# 11. AI CHAT API
# ============================================

@app.route("/api/chat", methods=["POST"])
def chat():

    global active_conversation_id

    data = request.get_json(silent=True) or {}

    message = data.get("message", "")

    if not isinstance(message, str):

        return jsonify({
            "error": "Invalid message."
        }), 400

    message = message.strip()

    # Optional uploaded document information.
    document_text = data.get("document_text", "")
    document_name = data.get("document_name", "")

    if not isinstance(document_text, str):

        return jsonify({
            "error": "Invalid document text."
        }), 400

    if not isinstance(document_name, str):

        return jsonify({
            "error": "Invalid document name."
        }), 400

    if len(document_text) > 20200:

        return jsonify({
            "error": "Document text exceeds the allowed limit."
        }), 400

    if len(document_name) > 255:

        return jsonify({
            "error": "Invalid document name."
        }), 400

    if not message:

        return jsonify({
            "error": "Please enter a message."
        }), 400

    if len(message) > 10000:

        return jsonify({
            "error": "Your message is too long."
        }), 400

    # Combine the user's question with the document text.
    message_for_ai = message

    if document_text.strip():

        message_for_ai += (
            "\n\n[Attached document: "
            + document_name
            + "]\n\n"
            + document_text
            + "\n\n[End of attached document]"
        )

    conversation_id = data.get("conversation_id")

    if conversation_id is not None:

        try:
            conversation_id = int(conversation_id)

        except (ValueError, TypeError):

            return jsonify({
                "error": "Invalid conversation ID."
            }), 400

        if conversation_id <= 0:

            return jsonify({
                "error": "Invalid conversation ID."
            }), 400

    else:

        conversation_id = active_conversation_id

    if conversation_id is None:

        conversation_id = create_conversation()

        active_conversation_id = conversation_id

    conversation = get_conversation(conversation_id)

    if not conversation:

        return jsonify({
            "error": "Conversation could not be found."
        }), 404

    try:

        # Restore the Gemini session before saving
        # the current message to avoid sending it twice.

        session = get_chat_session(conversation_id)

        previous_messages = get_messages(conversation_id)

        saved = add_message(
            conversation_id,
            "user",
            message_for_ai
        )

        if not saved:

            raise RuntimeError(
                "Could not save the user's message."
            )

        # Automatically title the first message.
        if not previous_messages:

            title = message[:60]

            if len(message) > 60:
                title += "..."

            rename_conversation(
                conversation_id,
                title
            )

        response = gemini_client.send_message(
            session,
            message_for_ai,
            conversation_id=str(conversation_id)
        )

        add_message(
            conversation_id,
            "assistant",
            response
        )

        return jsonify({
            "response": response,
            "conversation_id": conversation_id
        })

    except Exception as error:

        print("Chat error:", error)

        return jsonify({
            "error": (
                "Qorvethyn could not process that message. "
                "Please try again."
            )
        }), 500


# ============================================
# 12. RETRIEVE SAVED MEMORIES
# ============================================

@app.route("/api/memories", methods=["GET"])
def get_memories():

    search_term = request.args.get(
        "search",
        ""
    ).strip()

    if search_term:
        memories = search_memories(search_term)
    else:
        memories = get_all_memories()

    return jsonify({
        "memories": memories
    })


# ============================================
# 13. ADD A NEW MEMORY
# ============================================

@app.route("/api/memories", methods=["POST"])
def add_memory():

    data = request.get_json(silent=True) or {}

    memory_text = data.get("memory", "")
    category = data.get("category", "general")

    if not isinstance(memory_text, str):

        return jsonify({
            "error": "Invalid memory text."
        }), 400

    if not isinstance(category, str):

        return jsonify({
            "error": "Invalid memory category."
        }), 400

    memory_text = memory_text.strip()
    category = category.strip().lower()

    if not memory_text:

        return jsonify({
            "error": "Please enter a memory."
        }), 400

    if len(memory_text) > 500:

        return jsonify({
            "error": "Memories must be 500 characters or fewer."
        }), 400

    allowed_categories = [
        "personal",
        "preferences",
        "projects",
        "general"
    ]

    if category not in allowed_categories:

        return jsonify({
            "error": "Invalid memory category."
        }), 400

    saved = save_memory(
        memory_text,
        category
    )

    if not saved:

        return jsonify({
            "error": (
                "This memory may already exist "
                "or could not be saved."
            )
        }), 409

    return jsonify({
        "message": "Memory saved successfully."
    }), 201


# ============================================
# 14. EDIT AN EXISTING MEMORY
# ============================================

@app.route(
    "/api/memories/<int:memory_id>",
    methods=["PUT"]
)
def edit_memory(memory_id):

    data = request.get_json(silent=True) or {}

    new_memory = data.get("memory", "")

    if not isinstance(new_memory, str):

        return jsonify({
            "error": "Invalid memory text."
        }), 400

    new_memory = new_memory.strip()

    if not new_memory:

        return jsonify({
            "error": "Memory cannot be empty."
        }), 400

    if len(new_memory) > 500:

        return jsonify({
            "error": "Memories must be 500 characters or fewer."
        }), 400

    updated = update_memory(
        memory_id,
        new_memory
    )

    if not updated:

        return jsonify({
            "error": "Memory could not be found."
        }), 404

    return jsonify({
        "message": "Memory updated successfully."
    })


# ============================================
# 15. DELETE AN EXISTING MEMORY
# ============================================

@app.route(
    "/api/memories/<int:memory_id>",
    methods=["DELETE"]
)
def remove_memory(memory_id):

    deleted = delete_memory(memory_id)

    if not deleted:

        return jsonify({
            "error": "Memory could not be found."
        }), 404

    return jsonify({
        "message": "Memory deleted successfully."
    })


# ============================================
# 16. HANDLE FILES THAT ARE TOO LARGE
# ============================================

@app.errorhandler(413)
def file_too_large(error):

    return jsonify({
        "error": "The document is too large. Maximum upload size is 5 MB."
    }), 413


# ============================================
# 16.1 HANDLE UNEXPECTED SERVER ERRORS
# ============================================

@app.errorhandler(500)
def internal_server_error(error):

    print("Unexpected server error:", error)

    return jsonify({
        "error": (
            "Something went wrong while processing "
            "your request. Please try again."
        )
    }), 500


@app.errorhandler(404)
def page_not_found(error):

    return jsonify({
        "error": "The requested page could not be found."
    }), 404


# ============================================
# 17. START THE LOCAL WEB SERVER
# ============================================

if __name__ == "__main__":

    print("Starting Qorvethyn...")
    print("Open http://127.0.0.1:5000 in your browser.")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
