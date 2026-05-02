
// Modal utilities
function showModal(modalId) {
    const modal = document.getElementById(modalId);
    modal.style.display = "flex";
    
    // Set today's date as default
    const dateInput = modal.querySelector('input[type="date"]');
    if (dateInput && !dateInput.value) {
        const today = new Date().toISOString().split('T')[0];
        dateInput.value = today;
    }
    
    // Focus on first input
    setTimeout(() => {
        const firstInput = modal.querySelector('select, input[type="number"]');
        if (firstInput) firstInput.focus();
    }, 100);
}

function hideModal(modalId) {
    const modal = document.getElementById(modalId);
    modal.style.display = "none";
    
    // Reset form
    const form = modal.querySelector('form');
    if (form) {
        form.reset();
    }
}

// Income Modal
function toggleIncomeModal() {
    const modal = document.getElementById("incomeModal");
    if (modal.style.display === "flex") {
        hideModal("incomeModal");
    } else {
        showModal("incomeModal");
    }
}

// Expense Modal
function toggleSpentModal() {
    const modal = document.getElementById("spentModal");
    if (modal.style.display === "flex") {
        hideModal("spentModal");
    } else {
        showModal("spentModal");
    }
}

// Transfer Modal
function toggleTransferModal() {
    const modal = document.getElementById("transferModal");
    if (modal.style.display === "flex") {
        hideModal("transferModal");
    } else {
        showModal("transferModal");
    }
}

// Enhanced click outside to close
window.onclick = function(event) {
    const modals = ["incomeModal", "spentModal", "transferModal"];
    
    modals.forEach(modalId => {
        const modal = document.getElementById(modalId);
        if (event.target === modal) {
            hideModal(modalId);
        }
    });
}

// Keyboard navigation
document.addEventListener('keydown', function(event) {
    if (event.key === 'Escape') {
        const modals = ["incomeModal", "spentModal", "transferModal"];
        modals.forEach(modalId => {
            const modal = document.getElementById(modalId);
            if (modal.style.display === "flex") {
                hideModal(modalId);
            }
        });
    }
});

// Form validation and submission feedback
document.addEventListener('DOMContentLoaded', function() {
    const forms = document.querySelectorAll('.modal-content form');
    
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const submitButton = form.querySelector('.submit-button');
            if (submitButton) {
                submitButton.textContent = 'Guardando...';
                submitButton.disabled = true;
            }
        });
        
        // Real-time validation
        const inputs = form.querySelectorAll('input[required], select[required]');
        inputs.forEach(input => {
            input.addEventListener('input', function() {
                validateForm(form);
            });
            
            input.addEventListener('change', function() {
                validateForm(form);
            });
        });
    });
});

function validateForm(form) {
    const requiredInputs = form.querySelectorAll('input[required], select[required]');
    const submitButton = form.querySelector('.submit-button');
    let isValid = true;
    
    requiredInputs.forEach(input => {
        if (!input.value.trim()) {
            isValid = false;
        }
    });
    
    if (submitButton) {
        submitButton.style.opacity = isValid ? '1' : '0.6';
    }
}

