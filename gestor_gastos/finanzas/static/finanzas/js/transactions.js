// Theme toggle functionality
function toggleTheme() {
    const body = document.body;
    const currentTheme = body.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    
    body.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
}

// Load saved theme on page load
document.addEventListener('DOMContentLoaded', function() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.body.setAttribute('data-theme', savedTheme);
    
    // Set today's date as default for new transaction
    const today = new Date().toISOString().split('T')[0];
    const transactionDateInput = document.getElementById('transaction_date');
    if (transactionDateInput) {
        transactionDateInput.value = today;
    }
});

// Modal functionality for Add Transaction
function openAddTransactionModal() {
    const modal = document.getElementById('addTransactionModal');
    modal.style.display = 'block';
    
    // Set today's date as default
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('transaction_date').value = today;
    
    // Clear form
    document.getElementById('account_id').value = '';
    document.getElementById('category_id').value = '';
    document.getElementById('amount').value = '';
    document.getElementById('description').value = '';
}

function closeAddTransactionModal() {
    const modal = document.getElementById('addTransactionModal');
    modal.style.display = 'none';
}

// Modal functionality for Edit Transaction
function openEditTransactionModal(transactionId, accountId, categoryId, amount, date, description) {
    const modal = document.getElementById('editTransactionModal');
    modal.style.display = 'block';
    
    // Populate form with current values
    document.getElementById('edit_transaction_id').value = transactionId;
    document.getElementById('edit_account_id').value = accountId;
    document.getElementById('edit_category_id').value = categoryId;
    document.getElementById('edit_amount').value = amount;
    document.getElementById('edit_transaction_date').value = date;
    document.getElementById('edit_description').value = description || '';
}

function closeEditTransactionModal() {
    const modal = document.getElementById('editTransactionModal');
    modal.style.display = 'none';
}

// Modal functionality for Delete Transaction
function openDeleteTransactionModal(transactionId) {
    const modal = document.getElementById('deleteTransactionModal');
    modal.style.display = 'block';
    
    document.getElementById('delete_transaction_id').value = transactionId;
}

function closeDeleteTransactionModal() {
    const modal = document.getElementById('deleteTransactionModal');
    modal.style.display = 'none';
}

// Close modals when clicking outside
window.onclick = function(event) {
    const addModal = document.getElementById('addTransactionModal');
    const editModal = document.getElementById('editTransactionModal');
    const deleteModal = document.getElementById('deleteTransactionModal');
    
    if (event.target === addModal) {
        closeAddTransactionModal();
    } else if (event.target === editModal) {
        closeEditTransactionModal();
    } else if (event.target === deleteModal) {
        closeDeleteTransactionModal();
    }
}

// Close modals with Escape key
document.addEventListener('keydown', function(event) {
    if (event.key === 'Escape') {
        closeAddTransactionModal();
        closeEditTransactionModal();
        closeDeleteTransactionModal();
    }
});

// Auto-submit filters form when values change
document.addEventListener('DOMContentLoaded', function() {
    const monthSelect = document.getElementById('month');
    const yearSelect = document.getElementById('year');
    const searchInput = document.getElementById('search');
    
    if (monthSelect) {
        monthSelect.addEventListener('change', function() {
            this.form.submit();
        });
    }
    
    if (yearSelect) {
        yearSelect.addEventListener('change', function() {
            this.form.submit();
        });
    }
    
    // Debounce search input
    if (searchInput) {
        let searchTimeout;
        searchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(() => {
                this.form.submit();
            }, 500); // Wait 500ms after user stops typing
        });
    }
});

// Form validation
function validateTransactionForm(formId) {
    const form = document.getElementById(formId);
    const accountId = form.querySelector('[name="account_id"]').value;
    const categoryId = form.querySelector('[name="category_id"]').value;
    const amount = form.querySelector('[name="amount"]').value;
    const date = form.querySelector('[name="transaction_date"]').value;
    
    if (!accountId) {
        alert('Por favor selecciona una cuenta.');
        return false;
    }
    
    if (!categoryId) {
        alert('Por favor selecciona una categoría.');
        return false;
    }
    
    if (!amount || parseFloat(amount) <= 0) {
        alert('Por favor ingresa una cantidad válida mayor a 0.');
        return false;
    }
    
    if (!date) {
        alert('Por favor selecciona una fecha.');
        return false;
    }
    
    return true;
}

// Add form validation to forms
document.addEventListener('DOMContentLoaded', function() {
    const addForm = document.querySelector('#addTransactionModal form');
    const editForm = document.querySelector('#editTransactionModal form');
    
    if (addForm) {
        addForm.addEventListener('submit', function(e) {
            if (!validateTransactionForm('addTransactionModal')) {
                e.preventDefault();
            }
        });
    }
    
    if (editForm) {
        editForm.addEventListener('submit', function(e) {
            if (!validateTransactionForm('editTransactionModal')) {
                e.preventDefault();
            }
        });
    }
});

// Smooth scrolling for pagination links
document.addEventListener('DOMContentLoaded', function() {
    const pageLinks = document.querySelectorAll('.page-link');
    pageLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            // Let the default behavior happen, but add smooth scroll to top
            setTimeout(() => {
                window.scrollTo({
                    top: 0,
                    behavior: 'smooth'
                });
            }, 100);
        });
    });
});

// Add loading state to buttons
function addLoadingState(button) {
    const originalText = button.textContent;
    button.textContent = 'Cargando...';
    button.disabled = true;
    
    // Remove loading state after form submission
    setTimeout(() => {
        button.textContent = originalText;
        button.disabled = false;
    }, 2000);
}

// Add loading states to form submissions
document.addEventListener('DOMContentLoaded', function() {
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function() {
            const submitButton = form.querySelector('button[type="submit"]');
            if (submitButton) {
                addLoadingState(submitButton);
            }
        });
    });
});