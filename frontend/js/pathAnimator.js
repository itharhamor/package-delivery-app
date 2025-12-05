const pathAnimator = {
    
    isAnimating: false,
    currentStep: 0,
    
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