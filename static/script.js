function openModal(id) {
    document.getElementById(id).classList.add('active');
}

function closeModal(id) {
    document.getElementById(id).classList.remove('active');
}

window.onclick = function(event) {
    if (event.target.classList.contains('modal')) {
        event.target.classList.remove('active');
    }
}

document.addEventListener('DOMContentLoaded', function() {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 500);
        }, 4000);
    });
    
    const path = window.location.pathname;
    const links = document.querySelectorAll('.sidebar-menu a');
    links.forEach(link => {
        if (link.getAttribute('href') === path) {
            link.classList.add('active');
        }
    });
    
    // Add scroll buttons
    addScrollButtons();
});

function confirmDelete(name) {
    return confirm(`Delete "${name}"?`);
}

// Scroll buttons functionality
function addScrollButtons() {
    if (document.querySelector('.main-content')) {
        const scrollTop = document.createElement('button');
        scrollTop.className = 'scroll-btn scroll-top';
        scrollTop.innerHTML = '<i class="fas fa-arrow-up"></i>';
        scrollTop.onclick = () => window.scrollTo({ top: 0, behavior: 'smooth' });
        
        const scrollBottom = document.createElement('button');
        scrollBottom.className = 'scroll-btn scroll-bottom';
        scrollBottom.innerHTML = '<i class="fas fa-arrow-down"></i>';
        scrollBottom.onclick = () => window.scrollTo({ top: document.body.scrollHeight, behavior: 'smooth' });
        
        document.body.appendChild(scrollTop);
        document.body.appendChild(scrollBottom);
        
        window.addEventListener('scroll', () => {
            const scrolled = window.scrollY;
            const height = document.body.scrollHeight - window.innerHeight;
            
            if (scrolled > 300) {
                scrollTop.classList.add('show');
            } else {
                scrollTop.classList.remove('show');
            }
            
            if (scrolled < height - 300) {
                scrollBottom.classList.add('show');
            } else {
                scrollBottom.classList.remove('show');
            }
        });
    }
}

// Print receipt function
function printReceipt(type, data) {
    const printWindow = window.open('', '', 'height=600,width=800');
    const currentDate = new Date().toLocaleString();
    
    let content = `
        <html>
        <head>
            <title>${type} Receipt</title>
            <style>
                body { font-family: Arial, sans-serif; padding: 20px; }
                .header { text-align: center; border-bottom: 2px solid #000; padding-bottom: 10px; margin-bottom: 20px; }
                .info { margin-bottom: 20px; }
                .info-row { display: flex; justify-content: space-between; margin-bottom: 5px; }
                table { width: 100%; border-collapse: collapse; }
                th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                th { background: #f0f0f0; }
                .footer { margin-top: 30px; text-align: center; font-size: 12px; }
            </style>
        </head>
        <body>
            <div class="header">
                <h1>AMIGA OS Construction</h1>
                <h2>${type} Receipt</h2>
                <p>${currentDate}</p>
            </div>
            <div id="content"></div>
            <div class="footer">
                <p>This is a computer-generated receipt</p>
            </div>
        </body>
        </html>
    `;
    
    printWindow.document.write(content);
    printWindow.document.close();
    printWindow.print();
}

// Search function for tables
function searchTable(tableId) {
    const input = document.querySelector('.search-box input');
    const filter = input.value.toUpperCase();
    const table = document.getElementById(tableId);
    const tr = table.getElementsByTagName('tr');
    
    for (let i = 1; i < tr.length; i++) {
        let txtValue = tr[i].textContent || tr[i].innerText;
        if (txtValue.toUpperCase().indexOf(filter) > -1) {
            tr[i].style.display = '';
        } else {
            tr[i].style.display = 'none';
        }
    }
}
