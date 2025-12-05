const gridRenderer = {
    
    currentGrid: null,
    
    /**
     * Render the grid on the page
     */
    render(gridData) {
        this.currentGrid = gridData;
        
        const container = document.getElementById('gridContainer');
        container.innerHTML = '';

        // Create grid element
        const gridElement = document.createElement('div');
        gridElement.id = 'grid';
        gridElement.style.gridTemplateColumns = `repeat(${gridData.m}, 50px)`;

        // Render cells (from top to bottom)
        for (let y = gridData.n - 1; y >= 0; y--) {
            for (let x = 0; x < gridData.m; x++) {
                const cell = this.createCell(x, y, gridData);
                gridElement.appendChild(cell);
            }
        }

        container.appendChild(gridElement);

        // Update grid info
        document.getElementById('gridDimensions').textContent = 
            `${gridData.m} × ${gridData.n} grid | ${gridData.stores.length} stores | ${gridData.customers.length} customers`;
        
        // Enable run buttons
        document.getElementById('runBtn').disabled = false;
        document.getElementById('runMultiTruckBtn').disabled = false;
    },

    /**
     * Create a single grid cell
     */
    createCell(x, y, gridData) {
        const cell = document.createElement('div');
        cell.className = 'cell';
        cell.dataset.x = x;
        cell.dataset.y = y;

        // Check what's in this cell
        const point = { x: x, y: y };

        // Check if it's a store
        if (this.isStore(point, gridData)) {
            cell.classList.add('store');
            const storeIndex = this.getStoreIndex(point, gridData);
            cell.textContent = `🏪${storeIndex + 1}`;
        }
        // Check if it's a customer
        else if (this.isCustomer(point, gridData)) {
            cell.classList.add('customer');
            const customerIndex = this.getCustomerIndex(point, gridData);
            cell.textContent = `🏠${customerIndex + 1}`;
        }
        // Check if it's a tunnel entrance
        if (this.isTunnel(point, gridData)) {
            cell.classList.add('tunnel');
            if (!cell.textContent) cell.textContent = '🚇';
        }
        
        // Regular cell (only if not store/customer/tunnel)
        if (!cell.textContent) {
            cell.textContent = '·';
        }
        
        // Store original text for path highlighting
        cell.dataset.originalText = cell.textContent;

        // Add blocked edges (walls)
        this.addBlockedEdges(cell, x, y, gridData);

        // Add coordinate label
        const coord = document.createElement('span');
        coord.className = 'coord';
        coord.textContent = `${x},${y}`;
        cell.appendChild(coord);

        return cell;
    },

    /**
     * Add visual indicators for blocked edges
     */
    addBlockedEdges(cell, x, y, gridData) {
        const point = { x: x, y: y };

        // Check each direction for blocked edges
        const directions = [
            { dir: 'right', dx: 1, dy: 0 },
            { dir: 'left', dx: -1, dy: 0 },
            { dir: 'top', dx: 0, dy: 1 },
            { dir: 'bottom', dx: 0, dy: -1 }
        ];

        for (const { dir, dx, dy } of directions) {
            const neighbor = { x: x + dx, y: y + dy };
            
            // Check if neighbor is in bounds
            if (neighbor.x >= 0 && neighbor.x < gridData.m && 
                neighbor.y >= 0 && neighbor.y < gridData.n) {
                
                const traffic = this.getTraffic(point, neighbor, gridData);
                
                // If traffic is 0, edge is blocked
                if (traffic === 0) {
                    cell.classList.add(`blocked-${dir}`);
                }
                // Otherwise show traffic level (1-3: low, 4+: high)
                else if (traffic > 0) {
                    const level = Math.min(traffic, 4);
                    cell.classList.add(`traffic-${dir}-${level}`);
                }
            } else {
                // Edge of grid - treat as blocked
                cell.classList.add(`blocked-${dir}`);
            }
        }
    },

    /**
     * Get traffic between two points
     */
    getTraffic(from, to, gridData) {
        if (!gridData.traffic) return -1;
        
        // Handle array format from backend
        if (Array.isArray(gridData.traffic)) {
            for (const edge of gridData.traffic) {
                if (edge.from && edge.to &&
                    edge.from.x === from.x && edge.from.y === from.y &&
                    edge.to.x === to.x && edge.to.y === to.y) {
                    return edge.cost || edge.value || -1;
                }
            }
        } else {
            // Handle object format (legacy)
            for (const [key, value] of Object.entries(gridData.traffic)) {
                try {
                    const edge = JSON.parse(key);
                    if (edge.from.x === from.x && edge.from.y === from.y &&
                        edge.to.x === to.x && edge.to.y === to.y) {
                        return value;
                    }
                } catch (e) {
                    // Skip malformed keys
                }
            }
        }
        return -1; // No data
    },

    /**
     * Check if point is a store
     */
    isStore(point, gridData) {
        return gridData.stores.some(s => s.x === point.x && s.y === point.y);
    },

    /**
     * Get store index for a point
     */
    getStoreIndex(point, gridData) {
        return gridData.stores.findIndex(s => s.x === point.x && s.y === point.y);
    },

    /**
     * Check if point is a customer
     */
    isCustomer(point, gridData) {
        return gridData.customers.some(c => c.x === point.x && c.y === point.y);
    },

    /**
     * Get customer index for a point
     */
    getCustomerIndex(point, gridData) {
        return gridData.customers.findIndex(c => c.x === point.x && c.y === point.y);
    },

    /**
     * Check if point is a tunnel entrance
     */
    isTunnel(point, gridData) {
        return gridData.tunnels.some(t => 
            (t.a.x === point.x && t.a.y === point.y) ||
            (t.b.x === point.x && t.b.y === point.y)
        );
    },

    /**
     * Highlight a path on the grid
     */
    highlightPath(path) {
        // Clear previous path
        document.querySelectorAll('.cell.path').forEach(cell => {
            cell.classList.remove('path');
        });
    }
};