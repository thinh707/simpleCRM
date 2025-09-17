// SimpleCRM Frontend JavaScript

class SimpleCRM {
    constructor() {
        this.token = localStorage.getItem('token');
        this.user = JSON.parse(localStorage.getItem('user') || '{}');
        this.baseURL = '/api';
        this.init();
    }

    init() {
        // Check if user is logged in
        if (!this.token && !window.location.pathname.includes('login')) {
            window.location.href = '/login';
            return;
        }

        // Set up UI
        this.setupEventListeners();
        this.loadUserInfo();
        this.loadNotifications();

        // Update UI based on user role
        this.updateUIForRole();
    }

    setupEventListeners() {
        // Sidebar toggle
        document.getElementById('sidebarCollapse')?.addEventListener('click', () => {
            document.getElementById('sidebar').classList.toggle('active');
        });

        // Logout
        window.logout = () => this.logout();
    }

    updateUIForRole() {
        if (this.user.role === 'sale') {
            // Hide manager-only features
            const managerOnly = document.getElementById('manager-only');
            if (managerOnly) {
                managerOnly.style.display = 'none';
            }
            const managerOnlyUsers = document.getElementById('manager-only-users');
            if (managerOnlyUsers) {
                managerOnlyUsers.style.display = 'none';
            }
        }
    }

    async makeRequest(endpoint, options = {}) {
        const config = {
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${this.token}`
            },
            ...options
        };

        try {
            const response = await fetch(`${this.baseURL}${endpoint}`, config);

            if (response.status === 401) {
                this.logout();
                return null;
            }

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || 'An error occurred');
            }

            return await response.json();
        } catch (error) {
            console.error('API Request failed:', error);
            this.showAlert('Lỗi: ' + error.message, 'danger');
            throw error;
        }
    }

    async login(username, password) {
        try {
            const response = await fetch(`${this.baseURL}/auth/login`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ username, password }),
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || 'Login failed');
            }

            const data = await response.json();
            this.token = data.access_token;
            this.user = data.user;

            localStorage.setItem('token', this.token);
            localStorage.setItem('user', JSON.stringify(this.user));

            window.location.href = '/dashboard';
        } catch (error) {
            console.error('Login failed:', error);
            this.showAlert('Đăng nhập thất bại: ' + error.message, 'danger');
        }
    }

    logout() {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        window.location.href = '/login';
    }

    loadUserInfo() {
        const displayElement = document.getElementById('user-display-name');
        if (displayElement && this.user.display_name) {
            displayElement.textContent = this.user.display_name;
        }
    }

    async loadNotifications() {
        try {
            const unreadCount = await this.makeRequest('/notifications/unread-count');
            if (unreadCount && unreadCount.unread_count > 0) {
                const badge = document.getElementById('notification-count');
                if (badge) {
                    badge.textContent = unreadCount.unread_count;
                    badge.style.display = 'inline';
                }
            }

            const notifications = await this.makeRequest('/notifications?limit=10');
            if (notifications) {
                this.updateNotificationDropdown(notifications);
            }
        } catch (error) {
            console.error('Failed to load notifications:', error);
        }
    }

    updateNotificationDropdown(notifications) {
        const dropdown = document.getElementById('notification-list');
        if (!dropdown) return;

        if (notifications.length === 0) {
            dropdown.innerHTML = '<li><span class="dropdown-item-text">Không có thông báo mới</span></li>';
            return;
        }

        dropdown.innerHTML = notifications.map(notification => `
            <li class="notification-item ${notification.is_read ? '' : 'unread'}">
                <a class="dropdown-item" href="#" onclick="crm.markNotificationRead(${notification.id})">
                    <strong>${notification.title}</strong><br>
                    <small class="text-muted">${this.formatDate(notification.created_at)}</small>
                </a>
            </li>
        `).join('');
    }

    async markNotificationRead(notificationId) {
        try {
            await this.makeRequest(`/notifications/${notificationId}/mark-read`, {
                method: 'PUT'
            });
            this.loadNotifications(); // Refresh notifications
        } catch (error) {
            console.error('Failed to mark notification as read:', error);
        }
    }

    showAlert(message, type = 'info') {
        // Create alert element
        const alert = document.createElement('div');
        alert.className = `alert alert-${type} alert-dismissible fade show`;
        alert.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;

        // Add to page
        const container = document.querySelector('.container-fluid');
        if (container) {
            container.insertBefore(alert, container.firstChild);

            // Auto dismiss after 5 seconds
            setTimeout(() => {
                alert.remove();
            }, 5000);
        }
    }

    formatDate(dateString) {
        const date = new Date(dateString);
        return date.toLocaleDateString('vi-VN', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    }

    formatCurrency(amount) {
        return new Intl.NumberFormat('vi-VN', {
            style: 'currency',
            currency: 'VND'
        }).format(amount);
    }

    // Customer related methods
    async loadCustomers(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        return await this.makeRequest(`/customers?${queryString}`);
    }

    async createCustomer(customerData) {
        return await this.makeRequest('/customers/add', {
            method: 'POST',
            body: JSON.stringify(customerData)
        });
    }

    async updateCustomer(customerId, customerData) {
        return await this.makeRequest(`/customers/${customerId}`, {
            method: 'PUT',
            body: JSON.stringify(customerData)
        });
    }

    async deleteCustomer(customerId) {
        return await this.makeRequest(`/customers/${customerId}`, {
            method: 'DELETE'
        });
    }

    async checkTaxCode(taxCode) {
        return await this.makeRequest(`/customers/check-tax-code/${taxCode}`);
    }

    // Activity related methods
    async loadActivities(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        return await this.makeRequest(`/activities?${queryString}`);
    }

    async createActivity(activityData) {
        return await this.makeRequest('/activities', {
            method: 'POST',
            body: JSON.stringify(activityData)
        });
    }

    // Dashboard methods
    async loadDashboardStats(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        return await this.makeRequest(`/dashboard/stats?${queryString}`);
    }

    async loadCustomersByIndustry() {
        return await this.makeRequest('/dashboard/customers-by-industry');
    }

    async loadRecentActivities(limit = 10) {
        return await this.makeRequest(`/dashboard/recent-activities?limit=${limit}`);
    }

    // Utility methods
    showLoading(element) {
        if (element) {
            element.innerHTML = '<div class="loading-spinner"></div>';
        }
    }

    hideLoading() {
        document.querySelectorAll('.loading-spinner').forEach(spinner => {
            spinner.remove();
        });
    }

    // Export functionality
    downloadExport(url, filename) {
        const link = document.createElement('a');
        link.href = url;
        link.download = filename;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }
}

// Initialize CRM app
const crm = new SimpleCRM();

// Make CRM available globally
window.crm = crm;