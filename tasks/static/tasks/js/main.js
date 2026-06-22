// Client-side interactions for TaskFlow Web Application

document.addEventListener('DOMContentLoaded', function() {
    
    // 1. Delete Confirmation Modal Population
    const deleteModal = document.getElementById('deleteModal');
    if (deleteModal) {
        deleteModal.addEventListener('show.bs.modal', function(event) {
            // Button that triggered the modal
            const button = event.relatedTarget;
            
            // Extract attributes from data-* attributes
            const taskId = button.getAttribute('data-task-id');
            const taskTitle = button.getAttribute('data-task-title');
            
            // Update the text element in modal body
            const modalTaskTitle = deleteModal.querySelector('#modal-task-title');
            if (modalTaskTitle) {
                modalTaskTitle.textContent = taskTitle;
            }
            
            // Update the delete form action URL dynamically
            const deleteForm = deleteModal.querySelector('#delete-form');
            if (deleteForm) {
                deleteForm.action = `/tasks/${taskId}/delete/`;
            }
        });
    }

    // 2. Auto-fade Alerts / Django Success & Error notifications after 5 seconds
    const alerts = document.querySelectorAll('.glass-alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            // Attempt to trigger Bootstrap's fade and close animation
            try {
                const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
                if (bsAlert) {
                    bsAlert.close();
                }
            } catch (e) {
                // Fallback direct styling removal if Bootstrap is not initialized
                alert.style.transition = 'opacity 0.5s ease';
                alert.style.opacity = '0';
                setTimeout(() => alert.remove(), 500);
            }
        }, 5000); // 5000 milliseconds = 5 seconds
    });

    // 3. Theme Toggle Functionality
    const themeToggleBtn = document.getElementById('theme-toggle');
    const themeToggleIcon = document.getElementById('theme-toggle-icon');
    
    if (themeToggleBtn && themeToggleIcon) {
        // Sync button/icon state with current theme
        function updateThemeUI(theme) {
            if (theme === 'light') {
                themeToggleIcon.className = 'bi bi-sun';
                themeToggleBtn.setAttribute('title', 'Switch to Dark Mode');
            } else {
                themeToggleIcon.className = 'bi bi-moon-stars';
                themeToggleBtn.setAttribute('title', 'Switch to Light Mode');
            }
        }
        
        // Initial setup on page load
        const currentTheme = document.documentElement.getAttribute('data-theme') || 'dark';
        updateThemeUI(currentTheme);
        
        // Click event listener
        themeToggleBtn.addEventListener('click', function() {
            const activeTheme = document.documentElement.getAttribute('data-theme');
            const newTheme = activeTheme === 'light' ? 'dark' : 'light';
            
            // Set theme attribute
            document.documentElement.setAttribute('data-theme', newTheme);
            // Save preference
            localStorage.setItem('theme', newTheme);
            // Update UI components
            updateThemeUI(newTheme);
        });
    }
    
});
