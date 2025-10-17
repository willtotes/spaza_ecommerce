function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}
const csrftoken = getCookie('csrftoken');

class CartManager {
    constructor() {
        this.updateCartCount();
    }
    async addToCart(productId, quantity = 1) {
        try {
            const response = await fetch('/api/cart/add/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrftoken,
                },
                body: JSON.stringify({
                    product_id: productId,
                    quantity: quantity
                })
            });
            if (response.ok) {
                this.showMessage('Product added to cart!', 'success');
                this.updateCartCount();
            } else {
                this.showMessage('Failed to add product to cart', 'danger');
            }
        } catch (error) {
            console.error('Error adding to cart:', error);
            this.showMessage('Error adding product to cart', 'danger');
        }
    }
    async updateCartCount() {
        try {
            const response = await fetch('/api/cart/count/');
            if (response.ok) {
                const data = await response.json();
                document.querySelectorAll('.cart-count').forEach(element => {
                    element.textContent = data.count;
                });
            }
        } catch (error) {
            console.error('Error updating cart count:', error);
        }
    }
    showMessage(message, type) {
        // Create toast notification
        const toast = document.createElement('div');
        toast.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
        toast.style.cssText = 'top: 20px; right: 20px; z-index: 1050; min-width: 300px;';
        toast.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        document.body.appendChild(toast);

        setTimeout(() => {
            if (toast.parentNode) {
                toast.parentNode.removeChild(toast);
            }
        }, 3000);
    }
}

document.addEventListener('DOMContentLoaded', function() {
    window.cartManager = new CartManager();
    
    // Add to cart buttons
    document.querySelectorAll('.add-to-cart').forEach(button => {
        button.addEventListener('click', function() {
            const productId = this.dataset.productId;
            window.cartManager.addToCart(productId);
        });
    });

    const searchForm = document.getElementById('search-form');
    if (searchForm) {
        searchForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const query = this.querySelector('input[name="q"]').value;
            window.location.href = `/products/?q=${encodeURIComponent(query)}`;
        });
    }
});