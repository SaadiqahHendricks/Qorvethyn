
// ============================================
// QORVETHYN - MEMORY LIBRARY
// ============================================


// 1. GET THE HTML ELEMENTS WE NEED

const memoryList = document.getElementById("memoryList");
const memoryCount = document.getElementById("memoryCount");

const memorySearch = document.getElementById("memorySearch");

const memoryModal = document.getElementById("memoryModal");
const addMemoryButton = document.getElementById("addMemoryButton");
const closeMemoryModal = document.getElementById("closeMemoryModal");

const memoryText = document.getElementById("memoryText");
const memoryCategory = document.getElementById("memoryCategory");

const modalTitle = document.getElementById("modalTitle");
const saveMemoryButton = document.getElementById("saveMemoryButton");
const memoryFormMessage = document.getElementById("memoryFormMessage");


// 2. TRACK THE MEMORY CURRENTLY BEING EDITED

// If editingMemoryId is null, we are adding a new memory.
// Otherwise, we are editing an existing memory.

let editingMemoryId = null;


// 3. LOAD MEMORIES FROM THE PYTHON BACKEND

async function loadMemories(search = "") {

    memoryList.textContent = "Loading memories...";

    try {

        // Build the URL, including the search term if one was entered.
        const url = `/api/memories?search=${encodeURIComponent(search)}`;

        const response = await fetch(url);

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || data.message || "Could not load memories.");
        }

        // Accept the memories list returned by the backend.
        const memories = Array.isArray(data) ? data : (data.memories || []);

        displayMemories(memories);

    } catch (error) {

        console.error("Memory loading error:", error);

        memoryList.textContent = "Unable to load memories. Please try again.";

    }

}


// 4. DISPLAY THE MEMORIES ON THE PAGE

function displayMemories(memories) {

    // Update the number displayed above the memory list.
    memoryCount.textContent = memories.length;

    // Clear the previous memory cards.
    memoryList.replaceChildren();

    // Show a message if there are no memories.
    if (memories.length === 0) {

        const emptyMessage = document.createElement("p");

        emptyMessage.className = "memory-empty";
        emptyMessage.textContent = "No memories found.";

        memoryList.appendChild(emptyMessage);

        return;

    }


    // Create a separate card for every memory.
    memories.forEach(memory => {

        const card = document.createElement("div");
        card.className = "memory-card";


        // Memory information container.
        const content = document.createElement("div");
        content.className = "memory-card-content";


        // Memory text.
        const text = document.createElement("p");
        text.className = "memory-card-text";
        text.textContent = memory.memory;


        // Memory category.
        const category = document.createElement("span");
        category.className = "memory-card-category";
        category.textContent = memory.category || "general";


        content.appendChild(text);
        content.appendChild(category);


        // Buttons container.
        const actions = document.createElement("div");
        actions.className = "memory-card-actions";


        // Edit button.
        const editButton = document.createElement("button");

        editButton.className = "memory-action-button";
        editButton.textContent = "Edit";

        editButton.addEventListener("click", () => {
            openEditMemory(memory);
        });


        // Delete button.
        const deleteButton = document.createElement("button");

        deleteButton.className = "memory-action-button memory-delete-button";
        deleteButton.textContent = "Delete";

        deleteButton.addEventListener("click", () => {
            deleteMemory(memory.id);
        });


        actions.appendChild(editButton);
        actions.appendChild(deleteButton);


        // Put everything together.
        card.appendChild(content);
        card.appendChild(actions);

        memoryList.appendChild(card);

    });

}


// 5. OPEN THE ADD MEMORY WINDOW

function openAddMemory() {

    editingMemoryId = null;

    modalTitle.textContent = "Add a memory";
    saveMemoryButton.textContent = "Save memory";

    memoryText.value = "";
    memoryCategory.value = "personal";

    // Categories can be selected when creating a new memory.
    memoryCategory.disabled = false;

    memoryFormMessage.textContent = "";

    memoryModal.classList.add("active");

    memoryText.focus();

}


// 6. OPEN THE EDIT MEMORY WINDOW

function openEditMemory(memory) {

    editingMemoryId = memory.id;

    modalTitle.textContent = "Edit memory";
    saveMemoryButton.textContent = "Update memory";

    memoryText.value = memory.memory;
    memoryCategory.value = memory.category || "general";

    // The current backend updates memory text only.
    // Keep the existing category unchanged while editing.
    memoryCategory.disabled = true;

    memoryFormMessage.textContent = "";

    memoryModal.classList.add("active");

    memoryText.focus();

}


// 7. CLOSE THE MEMORY WINDOW

function closeModal() {

    memoryModal.classList.remove("active");

    memoryText.value = "";
    memoryFormMessage.textContent = "";

    editingMemoryId = null;

    memoryCategory.disabled = false;

}


// 8. SAVE A NEW MEMORY OR UPDATE AN EXISTING ONE

async function saveMemory() {

    const memory = memoryText.value.trim();
    const category = memoryCategory.value;

    // Do not allow empty memories.
    if (!memory) {

        memoryFormMessage.textContent = "Please enter something to remember.";

        return;

    }

    saveMemoryButton.disabled = true;
    saveMemoryButton.textContent = "Saving...";

    try {

        let response;

        // If an ID exists, update that memory.
        if (editingMemoryId !== null) {

            response = await fetch(`/api/memories/${editingMemoryId}`, {

                method: "PUT",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    memory: memory
                })

            });

        }

        // Otherwise, create a new memory.
        else {

            response = await fetch("/api/memories", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    memory: memory,
                    category: category
                })

            });

        }


        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || data.message || "Could not save memory.");
        }


        // Close the window and refresh the list.
        closeModal();

        await loadMemories(memorySearch.value.trim());

    } catch (error) {

        console.error("Memory saving error:", error);

        memoryFormMessage.textContent = error.message;

    } finally {

        saveMemoryButton.disabled = false;
        saveMemoryButton.textContent =
            editingMemoryId !== null ? "Update memory" : "Save memory";

    }

}


// 9. DELETE A MEMORY

async function deleteMemory(memoryId) {

    // Ask for confirmation before permanently deleting a memory.
    const confirmed = confirm(
        "Are you sure you want to delete this memory?"
    );

    if (!confirmed) {
        return;
    }

    try {

        const response = await fetch(`/api/memories/${memoryId}`, {

            method: "DELETE"

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || data.message || "Could not delete memory.");
        }

        // Refresh the list after deletion.
        await loadMemories(memorySearch.value.trim());

    } catch (error) {

        console.error("Memory deletion error:", error);

        alert(error.message);

    }

}


// 10. CONNECT THE BUTTONS TO THEIR FUNCTIONS

addMemoryButton.addEventListener("click", openAddMemory);

closeMemoryModal.addEventListener("click", closeModal);

saveMemoryButton.addEventListener("click", saveMemory);


// Close the window when clicking outside its content.
memoryModal.addEventListener("click", (event) => {

    if (event.target === memoryModal) {
        closeModal();
    }

});


// Search memories whenever the search box changes.
memorySearch.addEventListener("input", () => {

    loadMemories(memorySearch.value.trim());

});


// 11. LOAD MEMORIES WHEN THE PAGE OPENS

loadMemories();

console.log("Qorvethyn Memory Library initialised.");
