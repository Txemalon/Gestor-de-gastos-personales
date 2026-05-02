// Funciones para manejar modales de categorías

// Modal para nueva categoría
function toggleNewCategoryModal() {
    const modal = document.getElementById('newCategoryModal');
    if (modal.style.display === 'flex') {
        modal.style.display = 'none';
        // Limpiar formulario
        document.getElementById('category_name').value = '';
        document.getElementById('category_type').value = 'account';
    } else {
        modal.style.display = 'flex';
    }
}

// Modal para editar categoría
function openEditCategoryModal(categoryId, categoryName, categoryType) {
    const modal = document.getElementById('editCategoryModal');
    
    // Llenar los campos del formulario
    document.getElementById('edit_category_id').value = categoryId;
    document.getElementById('edit_category_name').value = categoryName;
    document.getElementById('edit_category_type').value = categoryType;
    
    modal.style.display = 'flex';
}

function closeEditCategoryModal() {
    const modal = document.getElementById('editCategoryModal');
    modal.style.display = 'none';
    
    // Limpiar formulario
    document.getElementById('edit_category_id').value = '';
    document.getElementById('edit_category_name').value = '';
    document.getElementById('edit_category_type').value = 'account';
}

// Modal para confirmar eliminación
function confirmDeleteCategory(categoryId, categoryName) {
    const modal = document.getElementById('deleteCategoryConfirmModal');
    
    // Llenar los datos de la categoría a eliminar
    document.getElementById('delete_category_id').value = categoryId;
    document.getElementById('delete_category_name').textContent = categoryName;
    
    modal.style.display = 'flex';
}

function closeDeleteCategoryModal() {
    const modal = document.getElementById('deleteCategoryConfirmModal');
    modal.style.display = 'none';
    
    // Limpiar datos
    document.getElementById('delete_category_id').value = '';
    document.getElementById('delete_category_name').textContent = '';
}

// Cerrar modales al hacer clic fuera de ellos
window.onclick = function(event) {
    const newModal = document.getElementById('newCategoryModal');
    const editModal = document.getElementById('editCategoryModal');
    const deleteModal = document.getElementById('deleteCategoryConfirmModal');
    
    if (event.target === newModal) {
        toggleNewCategoryModal();
    } else if (event.target === editModal) {
        closeEditCategoryModal();
    } else if (event.target === deleteModal) {
        closeDeleteCategoryModal();
    }
}

// Funcionalidad del toggle de tema (reutilizada del dashboard)
document.addEventListener('DOMContentLoaded', function() {
    const themeToggle = document.getElementById('themeToggle');
    const body = document.body;

    // Cargar tema guardado
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme) {
        body.classList.add(savedTheme);
    }

    themeToggle.addEventListener('click', function() {
        if (body.classList.contains('dark-theme')) {
            body.classList.remove('dark-theme');
            localStorage.setItem('theme', '');
        } else {
            body.classList.add('dark-theme');
            localStorage.setItem('theme', 'dark-theme');
        }
    });
});

// Validación de formularios
document.addEventListener('DOMContentLoaded', function() {
    // Validar formulario de nueva categoría
    const newCategoryForm = document.querySelector('#newCategoryModal form');
    if (newCategoryForm) {
        newCategoryForm.addEventListener('submit', function(e) {
            const categoryName = document.getElementById('category_name').value.trim();
            const categoryType = document.getElementById('category_type').value;
            
            if (!categoryName) {
                e.preventDefault();
                alert('Por favor, ingresa un nombre para la categoría.');
                return;
            }
            
            if (!categoryType) {
                e.preventDefault();
                alert('Por favor, selecciona un tipo de categoría.');
                return;
            }
        });
    }
    
    // Validar formulario de editar categoría
    const editCategoryForm = document.querySelector('#editCategoryModal form');
    if (editCategoryForm) {
        editCategoryForm.addEventListener('submit', function(e) {
            const categoryName = document.getElementById('edit_category_name').value.trim();
            const categoryType = document.getElementById('edit_category_type').value;
            
            if (!categoryName) {
                e.preventDefault();
                alert('Por favor, ingresa un nombre para la categoría.');
                return;
            }
            
            if (!categoryType) {
                e.preventDefault();
                alert('Por favor, selecciona un tipo de categoría.');
                return;
            }
        });
    }
});