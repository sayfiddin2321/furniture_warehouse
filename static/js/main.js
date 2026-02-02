// Asosiy JavaScript fayli

// DOM yuklanganda
document.addEventListener('DOMContentLoaded', function() {
    // Auto-hide alertlar
    setTimeout(function() {
        $('.alert').alert('close');
    }, 5000);
    
    // Form validation
    initFormValidation();
    
    // Table sort
    initTableSort();
    
    // Quantity validation
    initQuantityValidation();
});

// Form validation
function initFormValidation() {
    const forms = document.querySelectorAll('.needs-validation');
    
    Array.from(forms).forEach(form => {
        form.addEventListener('submit', event => {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });
}

// Jadval sort
function initTableSort() {
    const sortableHeaders = document.querySelectorAll('th[data-sort]');
    
    sortableHeaders.forEach(header => {
        header.style.cursor = 'pointer';
        header.addEventListener('click', function() {
            const table = this.closest('table');
            const columnIndex = Array.from(this.parentNode.children).indexOf(this);
            const sortDirection = this.dataset.sortDirection === 'asc' ? 'desc' : 'asc';
            
            // Barcha headerlardan sort yo'nalishini olib tashlash
            sortableHeaders.forEach(h => {
                h.dataset.sortDirection = '';
                h.querySelector('.sort-icon')?.remove();
            });
            
            // Joriy header uchun yo'nalishni belgilash
            this.dataset.sortDirection = sortDirection;
            
            // Sort icon qo'shish
            const icon = document.createElement('i');
            icon.className = sortDirection === 'asc' 
                ? 'fas fa-sort-up ms-2 sort-icon' 
                : 'fas fa-sort-down ms-2 sort-icon';
            this.appendChild(icon);
            
            // Jadvalni sort qilish
            sortTable(table, columnIndex, sortDirection);
        });
    });
}

// Jadval sort funksiyasi
function sortTable(table, column, direction) {
    const tbody = table.querySelector('tbody');
    const rows = Array.from(tbody.querySelectorAll('tr'));
    
    rows.sort((a, b) => {
        const aValue = a.children[column].textContent.trim();
        const bValue = b.children[column].textContent.trim();
        
        // Raqamli sort
        if (!isNaN(aValue) && !isNaN(bValue)) {
            return direction === 'asc' 
                ? parseFloat(aValue) - parseFloat(bValue)
                : parseFloat(bValue) - parseFloat(aValue);
        }
        
        // Matnli sort
        return direction === 'asc'
            ? aValue.localeCompare(bValue)
            : bValue.localeCompare(aValue);
    });
    
    // Yangi tartibda qayta joylashtirish
    rows.forEach(row => tbody.appendChild(row));
}

// Miqdor validatsiyasi
function initQuantityValidation() {
    const quantityInputs = document.querySelectorAll('input[name="quantity"], input[name="min_quantity"]');
    
    quantityInputs.forEach(input => {
        input.addEventListener('change', function() {
            const value = parseInt(this.value);
            
            if (isNaN(value) || value < 0) {
                this.value = 0;
                showToast('Miqdor manfiy bo\'lishi mumkin emas!', 'warning');
            }
        });
    });
}

// Toast notification
function showToast(message, type = 'info') {
    // Toast konteyneri mavjudligini tekshirish
    let toastContainer = document.getElementById('toast-container');
    
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        toastContainer.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            z-index: 1050;
            min-width: 300px;
        `;
        document.body.appendChild(toastContainer);
    }
    
    // Toast yaratish
    const toastId = 'toast-' + Date.now();
    const toast = document.createElement('div');
    toast.id = toastId;
    toast.className = `toast align-items-center text-bg-${type} border-0`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                ${message}
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    toastContainer.appendChild(toast);
    
    // Bootstrap Toast ishga tushirish
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
    
    // Toast o'chgandan keyin olib tashlash
    toast.addEventListener('hidden.bs.toast', function() {
        this.remove();
    });
}

// Export funksiyalari
function exportToCSV(tableId, filename) {
    const table = document.getElementById(tableId);
    const rows = table.querySelectorAll('tr');
    const csv = [];
    
    rows.forEach(row => {
        const rowData = [];
        const cells = row.querySelectorAll('td, th');
        
        cells.forEach(cell => {
            // Tugma va ikonkalarni olib tashlash
            const cellClone = cell.cloneNode(true);
            cellClone.querySelectorAll('button, .btn, .badge, i').forEach(el => el.remove());
            rowData.push(cellClone.textContent.trim());
        });
        
        csv.push(rowData.join(','));
    });
    
    const csvContent = csv.join('\n');
    downloadFile(csvContent, filename + '.csv', 'text/csv');
}

function exportToPDF(tableId, filename) {
    // Soddalashtirilgan PDF yaratish (to'liq versiya uchun jsPDF kutubxonasi kerak)
    window.print();
}

function downloadFile(content, filename, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

// Barcode scanner simulation
function simulateBarcodeScan(inputId) {
    const input = document.getElementById(inputId);
    if (input) {
        // Demo uchun random barcode
        const randomBarcode = '880' + Math.floor(Math.random() * 1000000000).toString().padStart(10, '0');
        input.value = randomBarcode;
        showToast('Barcode skanerlandi: ' + randomBarcode, 'success');
    }
}

// Inventory calculations
function calculateTotalValue(price, quantity) {
    return (parseFloat(price) * parseInt(quantity)).toFixed(2);
}

// Real-time stock update
function updateStockDisplay(productId, newQuantity) {
    const stockElement = document.querySelector(`[data-product-id="${productId}"] .stock-quantity`);
    if (stockElement) {
        const oldQuantity = parseInt(stockElement.textContent);
        stockElement.textContent = newQuantity;
        
        // Stilni yangilash
        stockElement.classList.remove('text-success', 'text-warning', 'text-danger');
        
        if (newQuantity <= 0) {
            stockElement.classList.add('text-danger');
            stockElement.innerHTML = '<i class="fas fa-times-circle"></i> ' + newQuantity;
        } else if (newQuantity <= 10) {
            stockElement.classList.add('text-warning');
            stockElement.innerHTML = '<i class="fas fa-exclamation-triangle"></i> ' + newQuantity;
        } else {
            stockElement.classList.add('text-success');
            stockElement.innerHTML = '<i class="fas fa-check-circle"></i> ' + newQuantity;
        }
    }
}