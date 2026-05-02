
//Income Modal
function toggleNewWalletModal() {
    const modal = document.getElementById("newWalletModal");
    modal.style.display = modal.style.display === "flex" ? "none" : "flex";
}

// Edit Modal Functions
function openEditModal(walletId, walletName, balance, categoryId) {
    const modal = document.getElementById("editWalletModal");
    document.getElementById("edit_wallet_id").value = walletId;
    document.getElementById("edit_wallet_name").value = walletName;
    document.getElementById("edit_balance").value = balance;
    document.getElementById("edit_category").value = categoryId;
    modal.style.display = "flex";
}

function closeEditModal() {
    const modal = document.getElementById("editWalletModal");
    modal.style.display = "none";
}

// Delete Modal Functions
function confirmDelete(walletId, walletName) {
    const modal = document.getElementById("deleteConfirmModal");
    document.getElementById("delete_wallet_id").value = walletId;
    document.getElementById("delete_wallet_name").textContent = walletName;
    modal.style.display = "flex";
}

function closeDeleteModal() {
    const modal = document.getElementById("deleteConfirmModal");
    modal.style.display = "none";
}

// Window click events for all modals
window.onclick = function(event) {
    const newWalletModal = document.getElementById("newWalletModal");
    const editWalletModal = document.getElementById("editWalletModal");
    const deleteConfirmModal = document.getElementById("deleteConfirmModal");
    
    if (event.target === newWalletModal) {
        newWalletModal.style.display = "none";
    }
    if (event.target === editWalletModal) {
        editWalletModal.style.display = "none";
    }
    if (event.target === deleteConfirmModal) {
        deleteConfirmModal.style.display = "none";
    }
}