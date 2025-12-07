const pathAnimator = {
    
    isAnimating: false,
    currentStep: 0,
    activeTrucks: new Map(), // Track active truck animations: truckId -> {x, y, color}
    
    /**
     * Animate truck moving along path
     */
    async animate(pathActions, startPoint, gridData = null) {
        if (this.isAnimating) {
            console.log('Animation already running');
            return;
        }

        this.isAnimating = true;
        this.currentStep = 0;

        let currentX = startPoint.x;
        let currentY = startPoint.y;

        // Array to store path points
        const pathPoints = [{ x: currentX, y: currentY }];

        for (const action of pathActions) {
            // Update position based on action
            switch (action.toLowerCase()) {
                case 'up':
                    currentY++;
                    break;
                case 'down':
                    currentY--;
                    break;
                case 'left':
                    currentX--;
                    break;
                case 'right':
                    currentX++;
                    break;
                case 'tunnel':
                    // Get tunnel exit point
                    if (gridData && gridData.tunnels) {
                        const tunnel = gridData.tunnels.find(t => 
                            (t.a.x === currentX && t.a.y === currentY) ||
                            (t.b.x === currentX && t.b.y === currentY)
                        );
                        if (tunnel) {
                            // Get exit point (the other end of tunnel)
                            if (tunnel.a.x === currentX && tunnel.a.y === currentY) {
                                currentX = tunnel.b.x;
                                currentY = tunnel.b.y;
                            } else {
                                currentX = tunnel.a.x;
                                currentY = tunnel.a.y;
                            }
                        }
                    }
                    break;
            }

            pathPoints.push({ x: currentX, y: currentY });

            // Animate this step
            await this.animateStep(currentX, currentY);
            this.currentStep++;
        }

        this.isAnimating = false;
        
        // Highlight the complete path
        gridRenderer.highlightPath(pathPoints);
    },

    /**
     * Filter path to only include outbound segments (store to customer)
     * Skips return segments (customer to store) since trucks return immediately
     * After each delivery, truck instantly appears back at store for next delivery
     * @param {Array} positions - Array of {x, y} position objects
     * @param {Object} gridData - Grid data with stores and customers
     * @param {Number} homeIndex - Index of the truck's home store
     * @returns {Array} Filtered positions array with store positions inserted after each customer
     */
    filterOutboundPath(positions, gridData, homeIndex) {
        if (!positions || positions.length === 0) return [];
        
        const homeStore = gridData.stores[homeIndex];
        
        // Create sets for quick lookup
        const storePositions = new Set();
        gridData.stores.forEach(s => {
            storePositions.add(`${s.x},${s.y}`);
        });
        
        const customerPositions = new Set();
        gridData.customers.forEach(c => {
            customerPositions.add(`${c.x},${c.y}`);
        });
        
        const filtered = [];
        let isReturning = false; // Track if we're in a return segment
        let lastStorePos = null; // Track the last store position we saw
        
        for (let i = 0; i < positions.length; i++) {
            const pos = positions[i];
            const posStr = `${pos.x},${pos.y}`;
            const isAtStore = storePositions.has(posStr);
            const isAtCustomer = customerPositions.has(posStr);
            
            // Always include the first position (starting store)
            if (i === 0) {
                filtered.push(pos);
                lastStorePos = pos;
                continue;
            }
            
            // If we reach a customer, include it and mark that we'll be returning next
            if (isAtCustomer) {
                filtered.push(pos);
                isReturning = true;
            }
            // If we're at a store (and not the first position), we've completed a return
            // Insert the store position so truck appears back at store for next delivery
            else if (isAtStore && i > 0) {
                if (isReturning) {
                    // Truck has returned - add store position so it appears back at store
                    // This allows the next outbound journey to start from the store
                    filtered.push(pos);
                    lastStorePos = pos;
                }
                isReturning = false;
            }
            // If we're outbound (not returning), include the position
            else if (!isReturning) {
                filtered.push(pos);
            }
            // If we're returning, skip this position (truck returns immediately, no animation)
        }
        
        return filtered;
    },

    /**
     * Animate multiple trucks concurrently
     * @param {Array} truckPaths - Array of {homeIndex, path, color} objects
     * @param {Object} gridData - Grid data with stores information
     */
    async animateMultiTruck(truckPaths, gridData) {
        if (this.isAnimating) {
            console.log('Animation already running');
            return;
        }

        this.isAnimating = true;
        this.activeTrucks.clear();

        // Clear previous truck markers
        document.querySelectorAll('.cell.truck').forEach(cell => {
            cell.classList.remove('truck');
        });

        const colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6'];
        const truckEmojis = ['🚚', '🚛', '🚜', '🚐', '🚗'];

        // Prepare truck data with colors and starting positions
        const trucks = truckPaths.map((truckPath, idx) => {
            const store = gridData.stores[truckPath.homeIndex];
            const color = colors[idx % colors.length];
            const emoji = truckEmojis[idx % truckEmojis.length];
            
            // Convert path strings to position objects
            const allPositions = truckPath.path.map(posStr => {
                const [x, y] = posStr.split(',').map(Number);
                return { x, y };
            });
            
            // Filter to only include outbound paths (store to customer)
            // Skip return paths since trucks return immediately
            const positions = this.filterOutboundPath(allPositions, gridData, truckPath.homeIndex);

            return {
                id: `truck-${idx}`,
                homeIndex: truckPath.homeIndex,
                positions: positions,
                color: color,
                emoji: emoji,
                currentIndex: 0,
                startX: store.x,
                startY: store.y
            };
        });

        // Initialize all trucks at their starting positions
        trucks.forEach(truck => {
            this.activeTrucks.set(truck.id, {
                x: truck.startX,
                y: truck.startY,
                color: truck.color,
                emoji: truck.emoji
            });
            this.updateTruckPosition(truck.id, truck.startX, truck.startY, truck.color, truck.emoji);
        });

        // Wait a bit before starting animation
        await this.sleep(300);

        // Animate all trucks concurrently
        const maxPathLength = Math.max(...trucks.map(t => t.positions.length));
        
        // Use a step-based approach where all trucks move one step at a time
        for (let step = 1; step < maxPathLength; step++) {
            const promises = [];

            trucks.forEach(truck => {
                if (step < truck.positions.length) {
                    const nextPos = truck.positions[step];
                    promises.push(
                        this.moveTruckToPosition(
                            truck.id,
                            nextPos.x,
                            nextPos.y,
                            truck.color,
                            truck.emoji
                        )
                    );
                }
            });

            // Wait for all trucks to complete this step before moving to next
            await Promise.all(promises);
            
            // Small delay between steps for visibility
            await this.sleep(200);
        }

        // Keep trucks visible at final positions for a moment
        await this.sleep(1000);

        // Optionally highlight completed paths
        trucks.forEach(truck => {
            const pathPoints = truck.positions.map(pos => ({ x: pos.x, y: pos.y }));
            // Could add path highlighting here if needed
        });

        this.isAnimating = false;
    },

    /**
     * Move a truck to a specific position
     */
    async moveTruckToPosition(truckId, x, y, color, emoji) {
        // Update active truck position
        this.activeTrucks.set(truckId, { x, y, color, emoji });
        
        // Update visual position
        this.updateTruckPosition(truckId, x, y, color, emoji);
        
        // Small delay for smooth animation
        await this.sleep(50);
    },

    /**
     * Update truck visual position on grid
     */
    updateTruckPosition(truckId, x, y, color, emoji) {
        // Remove truck from previous position (if any)
        const previousCells = document.querySelectorAll(`.cell[data-truck-id="${truckId}"]`);
        previousCells.forEach(cell => {
            cell.removeAttribute('data-truck-id');
            // Check if another truck is at this position
            const otherTrucks = cell.querySelectorAll('.truck-number');
            if (otherTrucks.length <= 1) {
                // No other trucks, restore original state
                if (!cell.classList.contains('store') && !cell.classList.contains('customer')) {
                    cell.style.backgroundColor = '';
                    cell.classList.remove('truck');
                    // Remove truck number if exists
                    const truckNumber = cell.querySelector('.truck-number');
                    if (truckNumber) {
                        truckNumber.remove();
                    }
                }
            }
        });

        // Add truck to new position
        const cell = document.querySelector(`.cell[data-x="${x}"][data-y="${y}"]`);
        if (cell) {
            cell.setAttribute('data-truck-id', truckId);
            cell.classList.add('truck');
            cell.style.backgroundColor = color;
            cell.style.zIndex = '10';
            cell.textContent = emoji;
            
            // Add or update truck number overlay
            let numberSpan = cell.querySelector('.truck-number');
            const truckNumber = truckId.split('-')[1];
            const truckNum = parseInt(truckNumber) + 1;
            
            if (!numberSpan) {
                numberSpan = document.createElement('span');
                numberSpan.className = 'truck-number';
                cell.appendChild(numberSpan);
            }
            numberSpan.textContent = truckNum;
        }
    },

    /**
     * Animate a single step
     */
    async animateStep(x, y) {
        // Remove previous truck
        document.querySelectorAll('.cell.truck').forEach(cell => {
            cell.classList.remove('truck');
        });

        // Add truck to new position
        const cell = document.querySelector(
            `.cell[data-x="${x}"][data-y="${y}"]`
        );

        if (cell) {
            const originalContent = cell.textContent;
            cell.classList.add('truck');
            cell.textContent = '🚚';

            // Wait for animation
            await this.sleep(500);

            // Restore original if not store/customer
            if (!cell.classList.contains('store') && 
                !cell.classList.contains('customer')) {
                cell.textContent = originalContent;
            }
        }
    },

    /**
     * Sleep utility
     */
    sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
};