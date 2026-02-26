// Main JavaScript file
document.addEventListener('DOMContentLoaded', function() {
    initializeUI();
    setupEventListeners();
});

function initializeUI() {
    // Initialize tooltips if any
    initializeTooltips();
    
    // Setup form validation
    setupFormValidation();
}

function setupEventListeners() {
    // Setup dropdown functionality for mobile
    const navDropdowns = document.querySelectorAll('.nav-dropdown');
    navDropdowns.forEach(dropdown => {
        dropdown.addEventListener('click', function(e) {
            if (window.innerWidth <= 768) {
                e.stopPropagation();
            }
        });
    });
    
    // Setup alert close buttons
    const alertCloseButtons = document.querySelectorAll('.alert-close');
    alertCloseButtons.forEach(button => {
        button.addEventListener('click', function() {
            this.parentElement.style.display = 'none';
        });
    });
    
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.display = 'none';
        }, 5000);
    });
}

function initializeTooltips() {
    // Placeholder for tooltip initialization
    // Can be extended with tooltip library if needed
}

function setupFormValidation() {
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            // Prevent submission only when the form is invalid.
            // Original logic erroneously prevented submission when valid.
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });
}

// Utility function to show notification
function showNotification(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    
    const icon = type === 'success' ? 'check-circle' : 
                 type === 'error' ? 'exclamation-circle' : 'info-circle';
    
    alertDiv.innerHTML = `
        <i class="fas fa-${icon}"></i>
        ${message}
        <button type="button" class="alert-close">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    document.querySelector('.main-content').insertBefore(alertDiv, document.querySelector('.main-content').firstChild);
    
    const closeBtn = alertDiv.querySelector('.alert-close');
    closeBtn.addEventListener('click', () => alertDiv.remove());
    
    setTimeout(() => alertDiv.remove(), 5000);
}

// Utility function to format date
function formatDate(date) {
    const options = { year: 'numeric', month: 'short', day: 'numeric' };
    return date.toLocaleDateString(undefined, options);
}

// Utility function to get date range
function getDateRange(startDate, endDate) {
    const dates = [];
    let current = new Date(startDate);
    
    while (current <= endDate) {
        dates.push(new Date(current));
        current.setDate(current.getDate() + 1);
    }
    
    return dates;
}

// Fetch with error handling
async function fetchWithError(url, options = {}) {
    try {
        // Ensure CSRF token sent for non-GET requests
        options.headers = options.headers || {};
        const method = (options.method || 'GET').toUpperCase();
        if (method !== 'GET' && window.csrf_token) {
            options.headers['X-CSRFToken'] = window.csrf_token;
        }

        const response = await fetch(url, options);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error('Fetch error:', error);
        showNotification('An error occurred. Please try again.', 'error');
        throw error;
    }
}

// Debounce function for performance
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Export functions for use in templates
window.showNotification = showNotification;
window.fetchWithError = fetchWithError;
window.getDateRange = getDateRange;
