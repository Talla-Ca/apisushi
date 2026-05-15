const BASE_URL = 'http://127.0.0.1:8000/api/v1';

const app = {
    currentRole: 'login',
    userRole: null,
    userName: null,
    menuCache: [],
    
    init() {
        this.bindEvents();
        this.checkHealth();
        
        // Polling para mantener datos actualizados
        setInterval(() => {
            if(this.currentRole === 'cocina') this.loadCocina(false);
            if(this.currentRole === 'mostrador') this.loadMostrador(false);
        }, 10000); // 10 segundos
        
        this.checkSession();
    },
    
    checkSession() {
        const storedRole = localStorage.getItem('sushi_role');
        const storedName = localStorage.getItem('sushi_name');
        if (storedRole) {
            this.userRole = storedRole;
            this.userName = storedName;
            this.updateNavForRole();
            this.switchView('inicio');
        } else {
            this.switchView('login');
        }
    },
    
    bindEvents() {
        // Navegación
        document.querySelectorAll('.nav-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
                e.currentTarget.classList.add('active');
                this.switchView(e.currentTarget.dataset.role);
            });
        });
    },
    
    async checkHealth() {
        try {
            const res = await fetch(`${BASE_URL}/health`);
            if (res.ok) {
                document.getElementById('apiStatus').className = 'status-indicator online';
                document.getElementById('apiStatus').innerHTML = '<i class="fa-solid fa-circle"></i> Conectado';
            }
        } catch (e) {
            document.getElementById('apiStatus').className = 'status-indicator offline';
            document.getElementById('apiStatus').innerHTML = '<i class="fa-solid fa-circle"></i> Desconectado';
            this.showToast('Error de conexión con la API', 'error');
        }
    },
    
    async login() {
        const user = document.getElementById('loginUsuario').value;
        const pass = document.getElementById('loginPassword').value;
        
        try {
            const res = await fetch(`${BASE_URL}/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ usuario: user, contraseña: pass })
            });
            const data = await res.json();
            
            if (res.ok) {
                this.userRole = data.rol;
                this.userName = data.nombre;
                localStorage.setItem('sushi_role', this.userRole);
                localStorage.setItem('sushi_name', this.userName);
                this.showToast(`Bienvenido ${this.userName}`, 'success');
                this.updateNavForRole();
                this.switchView('inicio');
            } else {
                this.showToast(data.detail || 'Error al iniciar sesión', 'error');
            }
        } catch(e) {
            this.showToast('Error de red', 'error');
        }
    },
    
    logout() {
        this.userRole = null;
        this.userName = null;
        localStorage.removeItem('sushi_role');
        localStorage.removeItem('sushi_name');
        document.getElementById('navRoles').style.display = 'none';
        document.getElementById('userLoggedName').style.display = 'none';
        this.switchView('login');
    },
    
    updateNavForRole() {
        if (!this.userRole) return;
        
        document.getElementById('navRoles').style.display = 'flex';
        document.getElementById('userLoggedName').style.display = 'inline-block';
        document.getElementById('userLoggedName').textContent = this.userName;
        
        const isAllAccess = this.userRole === 'admin';
        document.querySelectorAll('.nav-btn[data-role]').forEach(btn => {
            const r = btn.dataset.role;
            if (r === 'inicio' || r === 'logout' || isAllAccess || r === this.userRole) {
                btn.style.display = 'flex';
            } else {
                btn.style.display = 'none';
            }
        });
    },
    
    switchView(role) {
        this.currentRole = role;
        document.querySelectorAll('.view-section').forEach(sec => sec.classList.remove('active'));
        document.getElementById(`view-${role}`).classList.add('active');
        
        // Cargar datos según rol
        switch(role) {
            case 'login': /* sin lógica extra */ break;
            case 'inicio': this.loadInicio(); break;
            case 'mesero': this.loadMesero(); break;
            case 'cocina': this.loadCocina(); break;
            case 'mostrador': this.loadMostrador(); break;
            case 'admin': this.loadAdminDashboard(); break;
        }
    },
    
    // --- MODALS ---
    showModal(id) {
        document.getElementById(id).classList.add('show');
        if (id === 'modalNuevaOrden') this.initNuevaOrden();
    },
    
    closeModal(id) {
        document.getElementById(id).classList.remove('show');
    },
    
    // --- TOASTS ---
    showToast(message, type = 'info') {
        const container = document.getElementById('toastContainer');
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        
        let icon = 'fa-circle-info';
        if (type === 'success') icon = 'fa-circle-check';
        if (type === 'error') icon = 'fa-circle-xmark';
        
        toast.innerHTML = `<i class="fa-solid ${icon}"></i> <span>${message}</span>`;
        container.appendChild(toast);
        
        setTimeout(() => {
            toast.style.animation = 'slideOutRight 0.3s ease-out forwards';
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    },
    
    // ==========================================
    // VISTA: INICIO
    // ==========================================
    async loadInicio() {
        try {
            const res = await fetch(`${BASE_URL}/reportes/estadisticas`);
            const data = await res.json();
            
            if (data.estado === 'exito') {
                const statsHTML = `
                    <div class="stats-grid mt-2">
                        <div class="stat-card glass-card">
                            <div class="stat-label">Ventas del Día</div>
                            <div class="stat-value">$${data.ventas.dia.toFixed(2)}</div>
                        </div>
                        <div class="stat-card glass-card">
                            <div class="stat-label">Órdenes Hoy</div>
                            <div class="stat-value">${data.ordenes.total}</div>
                        </div>
                        <div class="stat-card glass-card">
                            <div class="stat-label">Platillos Pendientes</div>
                            <div class="stat-value">${data.cocina.total_pendientes}</div>
                        </div>
                    </div>
                `;
                document.getElementById('inicioQuickStats').innerHTML = statsHTML;
            }
        } catch (e) {
            console.error('Error loadInicio', e);
        }
    },
    
    // ==========================================
    // VISTA: MESERO
    // ==========================================
    async loadMesero() {
        try {
            const res = await fetch(`${BASE_URL}/ordenes/estado/Pendiente`);
            const data = await res.json();
            
            const container = document.getElementById('meseroOrdenesContainer');
            if (data.total === 0) {
                container.innerHTML = `<div class="glass-card text-center w-100" style="grid-column: 1/-1;">
                    <i class="fa-solid fa-clipboard-list fa-3x text-muted mb-2"></i>
                    <p>No hay órdenes pendientes en este momento.</p>
                </div>`;
                return;
            }
            
            let html = '';
            data.datos.forEach(orden => {
                html += `
                <div class="glass-card order-card">
                    <div class="order-header">
                        <div>
                            <div class="order-id">${orden.id_orden}</div>
                            <div class="order-meta">Mesa ${orden.id_mesa} • ${orden.mesero}</div>
                        </div>
                        <span class="badge-status status-pendiente">${orden.estado_general}</span>
                    </div>
                    <div class="order-items">
                        ${orden.platillos.map(p => `
                            <div class="order-item-row">
                                <span>${p.cantidad}x ${p.nombre_platillo}</span>
                                <span>${p.estado_preparacion === 'Listo' ? '<i class="fa-solid fa-check text-success"></i>' : '<i class="fa-solid fa-clock text-warning"></i>'}</span>
                            </div>
                        `).join('')}
                    </div>
                    <div class="order-footer">
                        <strong>Total: $${orden.total.toFixed(2)}</strong>
                    </div>
                </div>`;
            });
            container.innerHTML = html;
        } catch (e) {
            this.showToast('Error cargando órdenes', 'error');
        }
    },
    
    async initNuevaOrden() {
        document.getElementById('formNuevaOrden').reset();
        document.getElementById('ordenItemsList').innerHTML = '';
        document.getElementById('ordenTotalEst').textContent = '0.00';
        window.currentOrderItems = [];
        
        try {
            const res = await fetch(`${BASE_URL}/menu`);
            const data = await res.json();
            this.menuCache = data.datos || [];
            
            this.renderVisualMenu();
        } catch (e) {
            this.showToast('Error cargando menú', 'error');
        }
    },
    
    renderVisualMenu() {
        const container = document.getElementById('ordenVisualMenu');
        container.innerHTML = '';
        this.menuCache.forEach(p => {
            const isSelected = window.currentOrderItems.find(i => i.id_platillo === p.id_platillo);
            container.innerHTML += `
                <div class="visual-menu-card ${isSelected ? 'selected' : ''}" onclick="app.addPlatilloToOrden('${p.id_platillo}')">
                    <div style="font-size:1.5rem; margin-bottom:5px;">🍣</div>
                    <div style="font-weight:600; font-size:0.9rem;">${p.nombre}</div>
                    <div class="price">$${p.precio}</div>
                </div>
            `;
        });
    },
    
    addPlatilloToOrden(id) {
        if (!id) return;
        
        const platillo = this.menuCache.find(p => p.id_platillo === id);
        
        // Verificar si ya existe
        const existing = window.currentOrderItems.find(i => i.id_platillo === id);
        if (existing) {
            existing.cantidad += 1;
        } else {
            window.currentOrderItems.push({
                id_platillo: id,
                nombre: platillo.nombre,
                precio: platillo.precio,
                cantidad: 1,
                notas: ''
            });
        }
        
        this.renderVisualMenu();
        this.renderOrdenItems();
    },
    
    removePlatillo(index) {
        window.currentOrderItems.splice(index, 1);
        this.renderVisualMenu();
        this.renderOrdenItems();
    },
    
    renderOrdenItems() {
        const list = document.getElementById('ordenItemsList');
        let html = '';
        let subtotal = 0;
        
        window.currentOrderItems.forEach((item, index) => {
            subtotal += item.precio * item.cantidad;
            html += `
                <div class="glass-card mt-2" style="padding: 0.75rem;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <strong>${item.nombre}</strong>
                        <div>
                            <span class="text-muted mr-2">$${item.precio} c/u</span>
                            <button type="button" class="btn-icon" style="width:25px;height:25px;" onclick="app.removePlatillo(${index})"><i class="fa-solid fa-trash text-danger"></i></button>
                        </div>
                    </div>
                    <div style="display:flex; gap:10px; margin-top:0.5rem; align-items:center;">
                        <input type="number" min="1" value="${item.cantidad}" onchange="window.currentOrderItems[${index}].cantidad=parseInt(this.value); app.renderOrdenItems()" style="width:60px; padding:0.2rem;">
                        <input type="text" placeholder="Notas (sin cebolla...)" value="${item.notas}" onchange="window.currentOrderItems[${index}].notas=this.value" style="flex-grow:1; padding:0.2rem;">
                    </div>
                </div>
            `;
        });
        
        list.innerHTML = html;
        const total = subtotal * 1.16; // Con IVA
        document.getElementById('ordenTotalEst').textContent = total.toFixed(2);
    },
    
    async submitNuevaOrden() {
        const id_mesa = parseInt(document.getElementById('ordenMesa').value);
        const mesero = document.getElementById('ordenMesero').value;
        const notas = document.getElementById('ordenNotas').value;
        
        if (!id_mesa || !mesero) {
            this.showToast('Mesa y mesero son obligatorios', 'error');
            return;
        }
        
        if (!window.currentOrderItems || window.currentOrderItems.length === 0) {
            this.showToast('Agrega al menos un platillo', 'error');
            return;
        }
        
        const payload = {
            id_mesa: id_mesa,
            mesero: mesero,
            notas_cliente: notas,
            platillos: window.currentOrderItems.map(i => ({
                id_platillo: i.id_platillo,
                cantidad: i.cantidad,
                notas: i.notas
            }))
        };
        
        try {
            const res = await fetch(`${BASE_URL}/ordenes`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(payload)
            });
            
            if (res.ok) {
                this.showToast('Orden creada exitosamente', 'success');
                this.closeModal('modalNuevaOrden');
                this.loadMesero();
            } else {
                throw new Error('Error en API');
            }
        } catch (e) {
            this.showToast('Error al crear orden', 'error');
        }
    },
    
    // ==========================================
    // VISTA: COCINA (KDS)
    // ==========================================
    async loadCocina(showToast = true) {
        try {
            const res = await fetch(`${BASE_URL}/cocina/pendientes`);
            const data = await res.json();
            
            const renderItems = (items) => {
                if (!items || items.length === 0) return '<div class="text-center text-muted py-2">Sin pedidos</div>';
                
                return items.map(p => `
                    <div class="kds-item-card ${p.estado_preparacion === 'En Preparacion' ? 'en-preparacion' : ''}">
                        <div class="kds-item-header">
                            <span class="kds-qty">${p.cantidad}x</span>
                            <span class="kds-dish">${p.nombre_platillo}</span>
                        </div>
                        <div class="text-muted" style="font-size: 0.85rem; margin-bottom: 0.5rem;">
                            Mesa ${p.id_mesa} | Orden: ${p.id_orden} | ${new Date(p.hora_pedido).toLocaleTimeString()}
                        </div>
                        ${p.notas ? `<div style="background:rgba(233,196,106,0.2); padding:0.5rem; border-radius:4px; margin-bottom:0.5rem; font-size:0.9rem;">⚠️ ${p.notas}</div>` : ''}
                        
                        <div style="display:flex; justify-content:flex-end; gap:0.5rem; margin-top:1rem;">
                            ${p.estado_preparacion === 'Pendiente' ? 
                                `<button class="btn btn-small btn-secondary" onclick="app.marcarEstado('${p.id_orden}', '${p.id_detalle}', 'En Preparacion')">Empezar</button>` 
                                : ''}
                            <button class="btn btn-small btn-success" onclick="app.marcarEstado('${p.id_orden}', '${p.id_detalle}', 'Listo')"><i class="fa-solid fa-check"></i> Listo</button>
                        </div>
                    </div>
                `).join('');
            };
            
            document.getElementById('kdsFriaItems').innerHTML = renderItems(data.datos.barra_fria);
            document.getElementById('kdsCalienteItems').innerHTML = renderItems(data.datos.cocina_caliente);
            
            if(showToast) this.showToast('KDS Actualizado');
        } catch (e) {
            if(showToast) this.showToast('Error cargando KDS', 'error');
        }
    },
    
    async marcarEstado(id_orden, id_detalle, estado) {
        try {
            const payload = { estado_preparacion: estado, usuario: 'Cocina Web' };
            const res = await fetch(`${BASE_URL}/cocina/${id_orden}/${id_detalle}`, {
                method: 'PUT',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(payload)
            });
            
            if (res.ok) {
                this.loadCocina(false);
            }
        } catch (e) {
            this.showToast('Error al actualizar estado', 'error');
        }
    },
    
    // ==========================================
    // VISTA: MOSTRADOR
    // ==========================================
    async loadMostrador(showToast = true) {
        try {
            const res = await fetch(`${BASE_URL}/mostrador/listos`);
            const data = await res.json();
            
            const container = document.getElementById('mostradorOrdenesContainer');
            
            if (data.total_listos === 0) {
                container.innerHTML = `<div class="glass-card text-center w-100" style="grid-column: 1/-1;">
                    <i class="fa-solid fa-bell-concierge fa-3x text-muted mb-2"></i>
                    <p>No hay órdenes listas para cobrar/entregar.</p>
                </div>`;
                return;
            }
            
            let html = '';
            data.datos.forEach(orden => {
                html += `
                <div class="glass-card order-card" style="border-top: 4px solid var(--success);">
                    <div class="order-header">
                        <div>
                            <div class="order-id">${orden.id_orden}</div>
                            <div class="order-meta">Mesa ${orden.id_mesa} • ${orden.mesero}</div>
                        </div>
                        <span class="badge-status status-nopagado">NO PAGADO</span>
                    </div>
                    <div class="order-items" style="max-height:100px; overflow-y:auto; margin-bottom:1rem;">
                        <ul style="padding-left:1.2rem; font-size:0.9rem; color:var(--text-secondary);">
                            ${orden.platillos.map(p => `<li>${p.cantidad}x ${p.nombre_platillo}</li>`).join('')}
                        </ul>
                    </div>
                    <div class="order-footer" style="flex-direction:column; gap:1rem;">
                        <div style="width:100%; display:flex; justify-content:space-between; font-size:1.2rem;">
                            <span>Total a cobrar:</span>
                            <strong>$${orden.total.toFixed(2)}</strong>
                        </div>
                        <button class="btn btn-primary w-100" onclick="app.initPago('${orden.id_orden}', ${orden.total})">
                            <i class="fa-solid fa-cash-register"></i> Cobrar Orden
                        </button>
                    </div>
                </div>`;
            });
            container.innerHTML = html;
        } catch (e) {
            if(showToast) this.showToast('Error cargando mostrador', 'error');
        }
    },
    
    initPago(id_orden, total) {
        window.currentPaymentOrder = id_orden;
        document.getElementById('pagoOrderId').textContent = id_orden;
        document.getElementById('pagoTotalMonto').textContent = total.toFixed(2);
        document.getElementById('formPago').reset();
        document.getElementById('pagoMontoRecibido').value = total.toFixed(2);
        this.showModal('modalPago');
    },
    
    async submitPago() {
        const metodo = document.getElementById('pagoMetodo').value;
        const monto = parseFloat(document.getElementById('pagoMontoRecibido').value);
        const cajero = document.getElementById('pagoCajero').value;
        
        if (!cajero) {
            this.showToast('Nombre de cajero requerido', 'error');
            return;
        }
        
        const payload = {
            monto_pagado: monto,
            metodo_pago: metodo,
            usuario: cajero
        };
        
        try {
            const res = await fetch(`${BASE_URL}/mostrador/${window.currentPaymentOrder}/pago`, {
                method: 'PUT',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(payload)
            });
            
            if (res.ok) {
                const data = await res.json();
                this.showToast(`Pago Exitoso. Cambio: $${data.cambio.toFixed(2)}`, 'success');
                this.closeModal('modalPago');
                this.loadMostrador();
            } else {
                const err = await res.json();
                this.showToast(err.detail || 'Error al procesar pago', 'error');
            }
        } catch (e) {
            this.showToast('Error de conexión', 'error');
        }
    },
    
    // ==========================================
    // VISTA: ADMIN
    // ==========================================
    async loadAdminDashboard() {
        const container = document.getElementById('adminContentArea');
        container.innerHTML = '<div class="text-center"><i class="fa-solid fa-spinner fa-spin fa-2x"></i></div>';
        
        try {
            const res = await fetch(`${BASE_URL}/reportes/estadisticas`);
            const data = await res.json();
            
            let html = `
                <div class="stats-grid">
                    <div class="stat-card glass-card">
                        <div class="stat-label">Ventas Hoy</div>
                        <div class="stat-value text-success">$${data.ventas.dia.toFixed(2)}</div>
                    </div>
                    <div class="stat-card glass-card">
                        <div class="stat-label">Órdenes Pagadas</div>
                        <div class="stat-value">${data.ordenes.pagadas} / ${data.ordenes.total}</div>
                    </div>
                    <div class="stat-card glass-card">
                        <div class="stat-label">Alertas Inventario</div>
                        <div class="stat-value ${data.inventario.bajo_stock > 0 ? 'text-danger' : 'text-success'}">
                            ${data.inventario.bajo_stock}
                        </div>
                    </div>
                </div>
            `;
            container.innerHTML = html;
        } catch (e) {
            this.showToast('Error cargando dashboard', 'error');
        }
    },
    
    async loadAdminInventario() {
        const container = document.getElementById('adminContentArea');
        container.innerHTML = '<div class="text-center"><i class="fa-solid fa-spinner fa-spin fa-2x"></i></div>';
        
        try {
            const res = await fetch(`${BASE_URL}/inventario`);
            const data = await res.json();
            
            let html = `
                <div class="glass-card" style="overflow-x:auto;">
                    <table style="width:100%; border-collapse: collapse; text-align:left;">
                        <thead>
                            <tr style="border-bottom: 1px solid var(--border);">
                                <th style="padding:1rem;">ID</th>
                                <th style="padding:1rem;">Ingrediente</th>
                                <th style="padding:1rem;">Stock Actual</th>
                                <th style="padding:1rem;">Mínimo</th>
                                <th style="padding:1rem;">Estado</th>
                            </tr>
                        </thead>
                        <tbody>
            `;
            
            data.datos.forEach(ing => {
                const isLow = ing.stock <= ing.stock_minimo;
                html += `
                    <tr style="border-bottom: 1px solid rgba(255,255,255,0.05);">
                        <td style="padding:1rem;">${ing.id_ingrediente}</td>
                        <td style="padding:1rem; font-weight:600;">${ing.nombre}</td>
                        <td style="padding:1rem;">${ing.stock} ${ing.unidad}</td>
                        <td style="padding:1rem;">${ing.stock_minimo}</td>
                        <td style="padding:1rem;">
                            ${isLow ? '<span class="badge status-nopagado">BAJO</span>' : '<span class="badge status-listo" style="background:var(--success)">OK</span>'}
                        </td>
                    </tr>
                `;
            });
            
            html += `</tbody></table></div>`;
            container.innerHTML = html;
            
        } catch (e) {
            this.showToast('Error cargando inventario', 'error');
        }
    }
};

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    app.init();
});
