
// ============================================
// QORVETHYN - FRONTEND APPLICATION
// ============================================


// ============================================
// 1. GET HTML ELEMENTS
// ============================================

const sidebar = document.getElementById("sidebar");
const menuButton = document.getElementById("menuButton");
const sidebarOverlay = document.getElementById("sidebarOverlay");

const messageInput = document.getElementById("messageInput");
const sendButton = document.getElementById("sendButton");

const messagesContainer = document.getElementById("messagesContainer");
const welcomeScreen = document.getElementById("welcomeScreen");

const newChatButton = document.getElementById("newChatButton");

const conversationList = document.getElementById("conversationList");
const conversationEmpty = document.getElementById("conversationEmpty");

const memoryNavigation = document.getElementById("memoryNavigation");
const settingsNavigation = document.getElementById("settingsNavigation");

// Document upload elements.
const attachFileButton = document.getElementById("attachFileButton");
const documentInput = document.getElementById("documentInput");
const attachmentStatus = document.getElementById("attachmentStatus");


// ============================================
// 2. CONVERSATION STORAGE AND SETTINGS
// ============================================

const ACTIVE_CONVERSATION_KEY = "qorvethyn_active_conversation_id";
const SETTINGS_KEY = "qorvethyn_settings";

let activeConversationId = localStorage.getItem(
    ACTIVE_CONVERSATION_KEY
);

if (
    !activeConversationId ||
    activeConversationId === "undefined" ||
    activeConversationId === "null"
) {
    activeConversationId = null;
    localStorage.removeItem(ACTIVE_CONVERSATION_KEY);
}


// Default settings.
const defaultSettings = {
    enterToSend: true,
    confirmDelete: true
};


// Load saved settings.
function loadSettings() {

    try {

        const savedSettings = JSON.parse(
            localStorage.getItem(SETTINGS_KEY)
        );

        return {
            ...defaultSettings,
            ...(savedSettings || {})
        };

    }
    catch (error) {

        return { ...defaultSettings };

    }
}


let appSettings = loadSettings();

let interfaceReady = false;


// ============================================
// 3. DOCUMENT ATTACHMENT STORAGE
// ============================================

// Stores the currently uploaded document.
// The original file is not permanently saved.

let attachedDocument = null;
let isUploadingDocument = false;


// Display the current attachment status.
function updateAttachmentStatus(message, visible = true) {

    if (!attachmentStatus) {
        return;
    }

    attachmentStatus.textContent = message;

    attachmentStatus.style.display = visible ? "block" : "none";
}


// Clear the currently selected attachment.
function clearAttachedDocument() {

    attachedDocument = null;

    if (documentInput) {
        documentInput.value = "";
    }

    updateAttachmentStatus("", false);
}


// ============================================
// 4. API RESPONSE HANDLING
// ============================================

async function readApiResponse(response) {

    const responseText = await response.text();

    let data;

    try {
        data = JSON.parse(responseText);
    }
    catch (error) {
        throw new Error(
            "The server returned an unexpected response. Check the Flask terminal."
        );
    }

    if (!response.ok) {
        throw new Error(
            data.error || data.message || "The server request failed."
        );
    }

    return data;
}


function getConversationId(data) {

    const id =
        data.conversation_id ??
        data.id ??
        data.conversation?.id;

    if (
        id === undefined ||
        id === null ||
        String(id).trim() === "" ||
        String(id) === "undefined" ||
        String(id) === "null"
    ) {
        return null;
    }

    return String(id);
}


function setActiveConversation(id) {

    if (!id) {
        throw new Error("The server did not provide a valid conversation ID.");
    }

    activeConversationId = String(id);

    localStorage.setItem(
        ACTIVE_CONVERSATION_KEY,
        activeConversationId
    );
}


// ============================================
// 5. MOBILE SIDEBAR
// ============================================

function toggleSidebar() {
    sidebar.classList.toggle("open");
    sidebarOverlay.classList.toggle("active");
}


function closeSidebar() {
    sidebar.classList.remove("open");
    sidebarOverlay.classList.remove("active");
}


menuButton.addEventListener("click", toggleSidebar);
sidebarOverlay.addEventListener("click", closeSidebar);


// ============================================
// 6. DISPLAY A MESSAGE
// ============================================

function displayMessage(sender, message) {

    const messageElement = document.createElement("div");
    messageElement.classList.add("message");

    const senderLabel = document.createElement("div");
    senderLabel.classList.add("message-label");
    senderLabel.textContent = sender;

    const messageContent = document.createElement("div");
    messageContent.classList.add("message-content");
    messageContent.textContent = message;

    messageElement.appendChild(senderLabel);
    messageElement.appendChild(messageContent);

    messagesContainer.appendChild(messageElement);

    messageElement.scrollIntoView({
        behavior: "smooth",
        block: "end"
    });

    return messageElement;
}


// ============================================
// 7. WELCOME SCREEN
// ============================================

function updateWelcomeScreen() {

    const hasMessages = messagesContainer.querySelector(".message");

    welcomeScreen.style.display = hasMessages ? "none" : "flex";
}


// ============================================
// 8. DOCUMENT UPLOAD
// ============================================

// Open the file selector.
if (attachFileButton && documentInput) {

    attachFileButton.addEventListener("click", () => {

        if (isUploadingDocument || sendButton.disabled) {
            return;
        }

        documentInput.click();

    });


    // Upload a selected document to Flask.
    documentInput.addEventListener("change", async function() {

        const file = documentInput.files[0];

        if (!file) {
            return;
        }

        const allowedExtensions = [".pdf", ".docx", ".txt"];

        const fileName = file.name.toLowerCase();

        const isAllowed = allowedExtensions.some(extension =>
            fileName.endsWith(extension)
        );

        if (!isAllowed) {

            alert("Please select a PDF, DOCX or TXT document.");

            documentInput.value = "";

            return;
        }


        // Maximum upload size: 5 MB.
        const maximumFileSize = 5 * 1024 * 1024;

        if (file.size > maximumFileSize) {

            alert("The document is too large. Maximum file size is 5 MB.");

            documentInput.value = "";

            return;
        }


        isUploadingDocument = true;

        attachFileButton.disabled = true;
        sendButton.disabled = true;

        updateAttachmentStatus(
            "Uploading and reading " + file.name + "..."
        );


        try {

            const formData = new FormData();

            formData.append("file", file);

            const response = await fetch("/api/upload", {
                method: "POST",
                body: formData
            });

            const data = await readApiResponse(response);

            attachedDocument = {
                filename: data.filename,
                text: data.text
            };

            updateAttachmentStatus(
                "Attached: " + data.filename +
                " — ready to send."
            );

        }
        catch (error) {

            console.error("Document upload error:", error);

            attachedDocument = null;

            documentInput.value = "";

            updateAttachmentStatus("", false);

            alert(error.message || "Could not upload this document.");

        }
        finally {

            isUploadingDocument = false;

            attachFileButton.disabled = false;

            sendButton.disabled = false;

        }

    });

}


// ============================================
// 9. RENAME A CONVERSATION
// ============================================

async function renameConversation(conversationId, currentTitle) {

    const newTitle = prompt(
        "Enter a new name for this conversation:",
        currentTitle || "New conversation"
    );

    if (newTitle === null) {
        return;
    }

    const trimmedTitle = newTitle.trim();

    if (!trimmedTitle) {
        alert("The conversation name cannot be empty.");
        return;
    }

    if (trimmedTitle.length > 80) {
        alert("The conversation name cannot exceed 80 characters.");
        return;
    }

    try {

        const response = await fetch(
            `/api/conversations/${encodeURIComponent(conversationId)}`,
            {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    title: trimmedTitle
                })
            }
        );

        await readApiResponse(response);

        await loadConversationList();

    }
    catch (error) {

        console.error("Rename conversation error:", error);
        alert(error.message);

    }
}


// ============================================
// 10. EXPORT A CONVERSATION
// ============================================

function exportConversation(conversationId) {

    // The Flask export route returns a downloadable text file.
    window.location.href =
        `/api/conversations/${encodeURIComponent(conversationId)}/export`;

}


// ============================================
// 11. DELETE A CONVERSATION
// ============================================

async function deleteConversation(conversationId, title) {

    if (appSettings.confirmDelete) {

        const confirmed = confirm(
            `Are you sure you want to delete "${title}"?\n\nThis will permanently delete its messages too.`
        );

        if (!confirmed) {
            return;
        }

    }

    try {

        const response = await fetch(
            `/api/conversations/${encodeURIComponent(conversationId)}`,
            {
                method: "DELETE"
            }
        );

        await readApiResponse(response);

        if (String(conversationId) === String(activeConversationId)) {

            activeConversationId = null;

            localStorage.removeItem(ACTIVE_CONVERSATION_KEY);

            messagesContainer.innerHTML = "";
            messageInput.value = "";
            messageInput.style.height = "auto";

            clearAttachedDocument();

            updateWelcomeScreen();

            await createNewConversation();

        }
        else {

            await loadConversationList();

        }

    }
    catch (error) {

        console.error("Delete conversation error:", error);
        alert(error.message);

    }
}


// ============================================
// 12. LOAD CONVERSATION HISTORY
// ============================================

async function loadConversationList() {

    try {

        const response = await fetch("/api/conversations");

        const data = await readApiResponse(response);

        const conversations = data.conversations || [];

        conversationList.innerHTML = "";

        if (!Array.isArray(conversations) || conversations.length === 0) {

            conversationEmpty.style.display = "block";
            conversationList.appendChild(conversationEmpty);

            return;
        }

        conversationEmpty.style.display = "none";

        conversations.forEach(conversation => {

            const conversationRow = document.createElement("div");

            conversationRow.classList.add("conversation-row");


            // Main button opens the conversation.
            const conversationButton = document.createElement("button");

            conversationButton.classList.add("conversation-item");

            if (
                String(conversation.id) ===
                String(activeConversationId)
            ) {
                conversationButton.classList.add("active");
            }

            const title = conversation.title || "New conversation";

            conversationButton.textContent = title;

            conversationButton.addEventListener("click", () => {
                openConversation(conversation.id);
            });


            // Export button.
            const exportButton = document.createElement("button");

            exportButton.type = "button";
            exportButton.textContent = "Export";
            exportButton.classList.add("conversation-action");
            exportButton.title = "Export conversation";

            exportButton.addEventListener("click", event => {

                event.stopPropagation();

                exportConversation(conversation.id);

            });


            // Rename button.
            const renameButton = document.createElement("button");

            renameButton.type = "button";
            renameButton.textContent = "Rename";
            renameButton.classList.add("conversation-action");
            renameButton.title = "Rename conversation";

            renameButton.addEventListener("click", event => {

                event.stopPropagation();

                renameConversation(conversation.id, title);

            });


            // Delete button.
            const deleteButton = document.createElement("button");

            deleteButton.type = "button";
            deleteButton.textContent = "Delete";
            deleteButton.classList.add("conversation-action");
            deleteButton.title = "Delete conversation";

            deleteButton.addEventListener("click", event => {

                event.stopPropagation();

                deleteConversation(conversation.id, title);

            });


            conversationRow.appendChild(conversationButton);
            conversationRow.appendChild(exportButton);
            conversationRow.appendChild(renameButton);
            conversationRow.appendChild(deleteButton);

            conversationList.appendChild(conversationRow);

        });

    }
    catch (error) {

        console.error("Conversation history error:", error);

    }
}


// ============================================
// 13. OPEN AN EXISTING CONVERSATION
// ============================================

async function openConversation(conversationId) {

    try {

        if (!conversationId) {
            throw new Error("Invalid conversation ID.");
        }

        const response = await fetch(
            `/api/conversations/${encodeURIComponent(conversationId)}`
        );

        const data = await readApiResponse(response);

        if (!data.conversation || !Array.isArray(data.messages)) {
            throw new Error("The conversation data is incomplete.");
        }

        const validId = getConversationId(data);

        if (!validId) {
            throw new Error("The server returned an invalid conversation ID.");
        }

        setActiveConversation(validId);

        // Attachments are cleared when switching conversations.
        clearAttachedDocument();

        messagesContainer.innerHTML = "";

        data.messages.forEach(message => {

            const sender = message.role === "user"
                ? "YOU"
                : "QORVETHYN";

            displayMessage(sender, message.content);

        });

        updateWelcomeScreen();

        await loadConversationList();

        closeSidebar();

        return true;

    }
    catch (error) {

        console.error("Open conversation error:", error);

        return false;

    }
}


// ============================================
// 14. CREATE A NEW CONVERSATION
// ============================================

async function createNewConversation() {

    newChatButton.disabled = true;

    try {

        const response = await fetch("/api/new-chat", {
            method: "POST"
        });

        const data = await readApiResponse(response);

        const newId = getConversationId(data);

        if (!newId) {
            throw new Error(
                "Flask created no usable conversation ID. Check the new-chat API response."
            );
        }

        setActiveConversation(newId);

        messagesContainer.innerHTML = "";

        clearAttachedDocument();

        updateWelcomeScreen();

        messageInput.value = "";
        messageInput.style.height = "auto";

        await loadConversationList();

        closeSidebar();

        messageInput.focus();

        return true;

    }
    catch (error) {

        console.error("New conversation error:", error);

        alert(error.message);

        return false;

    }
    finally {

        newChatButton.disabled = false;

    }
}


newChatButton.addEventListener("click", createNewConversation);


// ============================================
// 15. SEND A MESSAGE TO QORVETHYN
// ============================================

async function sendMessage() {

    const message = messageInput.value.trim();

    if (!message) {
        return;
    }

    if (!interfaceReady) {
        alert("Qorvethyn is still starting. Please wait a moment.");
        return;
    }

    if (!activeConversationId) {
        alert("Please start a new conversation first.");
        return;
    }

    if (isUploadingDocument) {
        alert("Please wait for the document to finish uploading.");
        return;
    }


    // Keep a reference to the attachment for this message.
    const documentToSend = attachedDocument;

    // Show the user's message in the chat.
    let displayedMessage = message;

    if (documentToSend) {

        displayedMessage += (
            "\n\nAttached document: " + documentToSend.filename
        );

    }

    displayMessage("YOU", displayedMessage);

    updateWelcomeScreen();

    messageInput.value = "";
    messageInput.style.height = "auto";

    sendButton.disabled = true;
    attachFileButton.disabled = true;


    // Show the loading indicator.
    const loadingElement = document.createElement("div");

    loadingElement.classList.add("message");
    loadingElement.textContent = "Qorvethyn is thinking...";
    loadingElement.style.color = "#A58D94";

    messagesContainer.appendChild(loadingElement);


    try {

        const response = await fetch("/api/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                message: message,

                conversation_id: activeConversationId,

                // Include the extracted document when one is attached.
                document_text: documentToSend
                    ? documentToSend.text
                    : "",

                document_name: documentToSend
                    ? documentToSend.filename
                    : ""

            })

        });

        const data = await readApiResponse(response);

        loadingElement.remove();

        const returnedId = getConversationId(data);

        if (returnedId) {
            setActiveConversation(returnedId);
        }

        if (!data.response) {
            throw new Error("Qorvethyn did not return a response.");
        }

        displayMessage("QORVETHYN", data.response);

        updateWelcomeScreen();

        // Clear the attachment only after a successful response.
        if (documentToSend === attachedDocument) {
            clearAttachedDocument();
        }

        await loadConversationList();

    }
    catch (error) {

        loadingElement.remove();

        displayMessage(
            "QORVETHYN",
            error.message || "Unable to connect. Please try again."
        );

        console.error("Message error:", error);

        // Keep the attachment available so it can be retried.
        if (documentToSend) {

            updateAttachmentStatus(
                "Still attached: " + documentToSend.filename +
                " — you can try sending again."
            );

        }

    }
    finally {

        sendButton.disabled = false;
        attachFileButton.disabled = false;

        messageInput.focus();

    }
}


// ============================================
// 16. SEND BUTTON AND ENTER KEY
// ============================================

sendButton.addEventListener("click", sendMessage);

messageInput.addEventListener("keydown", function(event) {

    if (
        event.key === "Enter" &&
        !event.shiftKey &&
        appSettings.enterToSend
    ) {

        event.preventDefault();

        sendMessage();

    }

});


// ============================================
// 17. AUTOMATIC TEXTAREA HEIGHT
// ============================================

messageInput.addEventListener("input", function() {

    messageInput.style.height = "auto";

    messageInput.style.height =
        Math.min(messageInput.scrollHeight, 150) + "px";

});


// ============================================
// 18. SETTINGS PANEL
// ============================================

function saveSettings() {

    localStorage.setItem(
        SETTINGS_KEY,
        JSON.stringify(appSettings)
    );

}


function createSettingsPanel() {

    // Avoid creating multiple panels.
    const existingPanel = document.getElementById("settingsPanel");

    if (existingPanel) {
        existingPanel.remove();
        return;
    }

    // Main overlay.
    const overlay = document.createElement("div");

    overlay.id = "settingsPanel";

    Object.assign(overlay.style, {
        position: "fixed",
        inset: "0",
        background: "rgba(0, 0, 0, 0.75)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        zIndex: "9999",
        padding: "20px"
    });


    // Settings window.
    const panel = document.createElement("div");

    Object.assign(panel.style, {
        width: "100%",
        maxWidth: "420px",
        background: "#1B0A10",
        border: "1px solid #5E0A1B",
        borderRadius: "12px",
        padding: "25px",
        color: "#FFE3E7",
        fontFamily: "inherit",
        boxSizing: "border-box"
    });


    // Heading.
    const heading = document.createElement("h2");

    heading.textContent = "Settings";

    Object.assign(heading.style, {
        margin: "0 0 8px",
        color: "#FFE3E7",
        fontSize: "22px"
    });


    // Description.
    const description = document.createElement("p");

    description.textContent =
        "Manage how Qorvethyn behaves.";

    Object.assign(description.style, {
        color: "#A58D94",
        fontSize: "13px",
        marginBottom: "25px"
    });


    // Create a setting row.
    function createSetting(labelText, descriptionText, settingKey) {

        const row = document.createElement("label");

        Object.assign(row.style, {
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            gap: "15px",
            padding: "15px 0",
            borderTop: "1px solid #3B1722",
            cursor: "pointer"
        });

        const textContainer = document.createElement("div");

        const label = document.createElement("div");

        label.textContent = labelText;

        Object.assign(label.style, {
            fontSize: "14px",
            fontWeight: "600"
        });

        const detail = document.createElement("div");

        detail.textContent = descriptionText;

        Object.assign(detail.style, {
            color: "#A58D94",
            fontSize: "12px",
            marginTop: "5px"
        });

        textContainer.appendChild(label);
        textContainer.appendChild(detail);


        const checkbox = document.createElement("input");

        checkbox.type = "checkbox";
        checkbox.checked = Boolean(appSettings[settingKey]);

        Object.assign(checkbox.style, {
            width: "18px",
            height: "18px",
            accentColor: "#D4112F",
            flexShrink: "0",
            cursor: "pointer"
        });

        checkbox.addEventListener("change", () => {

            appSettings[settingKey] = checkbox.checked;

            saveSettings();

        });

        row.appendChild(textContainer);
        row.appendChild(checkbox);

        return row;
    }


    const enterSetting = createSetting(
        "Enter to send",
        "Press Enter to send a message. Shift + Enter creates a new line.",
        "enterToSend"
    );

    const deleteSetting = createSetting(
        "Confirm before deleting",
        "Ask for confirmation before permanently deleting a conversation.",
        "confirmDelete"
    );


    // Close button.
    const closeButton = document.createElement("button");

    closeButton.type = "button";
    closeButton.textContent = "Close";

    Object.assign(closeButton.style, {
        width: "100%",
        marginTop: "20px",
        padding: "11px",
        border: "none",
        borderRadius: "7px",
        background: "#D4112F",
        color: "#FFFFFF",
        fontSize: "13px",
        fontWeight: "600",
        cursor: "pointer"
    });

    closeButton.addEventListener("click", () => {
        overlay.remove();
    });


    // Assemble the panel.
    panel.appendChild(heading);
    panel.appendChild(description);
    panel.appendChild(enterSetting);
    panel.appendChild(deleteSetting);
    panel.appendChild(closeButton);

    overlay.appendChild(panel);

    // Clicking outside the panel closes it.
    overlay.addEventListener("click", event => {

        if (event.target === overlay) {
            overlay.remove();
        }

    });

    document.body.appendChild(overlay);

}


if (settingsNavigation) {

    settingsNavigation.addEventListener("click", () => {

        createSettingsPanel();

        closeSidebar();

    });

}


// ============================================
// 19. MEMORY LIBRARY NAVIGATION
// ============================================

if (memoryNavigation) {

    memoryNavigation.addEventListener("click", () => {
        window.location.href = "/memory";
    });

}


// ============================================
// 20. INITIALISE THE INTERFACE
// ============================================

async function initialiseInterface() {

    console.log("Initialising Qorvethyn...");

    interfaceReady = false;

    await loadConversationList();

    if (activeConversationId) {

        const restored = await openConversation(activeConversationId);

        if (restored) {

            console.log("Previous conversation restored.");

            interfaceReady = true;

            return;

        }

        activeConversationId = null;

        localStorage.removeItem(ACTIVE_CONVERSATION_KEY);

    }

    const created = await createNewConversation();

    if (created) {

        interfaceReady = true;

        console.log("Qorvethyn is ready.");

    }
    else {

        console.error("Qorvethyn could not initialise.");

    }

}


// Start the application.
initialiseInterface();
