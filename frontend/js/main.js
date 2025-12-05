// Global state
let currentGridData = null;

// Initialize when page loads
document.addEventListener('DOMContentLoaded', async () => {
    console.log('Package Delivery Visualizer loaded');

    // Auto-detect backend
    updateStatus('🔍 Detecting backend...', 'running');
    const backendType = await apiService.detectBackend();

    if (backendType === 'python') {
        updateStatus('✅ Connected to Python backend (port 5000)', 'success');
    } else if (backendType === 'java') {
        updateStatus('✅ Connected to Java backend (port 8080)', 'success');
    } else {
        updateStatus('⚠️ Backend not running! Start the backend server first.', 'error');
        alert('Backend server is not running!\n\nPlease start one of the following:\n\nPython Backend:\n  cd backend_python\n  python app.py\n\nJava Backend:\n  cd backend\n  compile.bat\n  run.bat');
    }

    // Set up event listeners
    setupEventListeners();
});

/**
 * Set up all event listeners
 */
function setupEventListeners() {
    // Generate Grid button
    document.getElementById('generateBtn').addEventListener('click', handleGenerateGrid);

    // Run Search button
    document.getElementById('runBtn').addEventListener('click', handleRunSearch);

    // Run Multi-Truck button
    document.getElementById('runMultiTruckBtn').addEventListener('click', handleRunMultiTruck);

    // Test grid buttons
    document.getElementById('testGrid1Btn').addEventListener('click', () => handleLoadTestGrid(1));
    document.getElementById('testGrid2Btn').addEventListener('click', () => handleLoadTestGrid(2));
    document.getElementById('testGrid3Btn').addEventListener('click', () => handleLoadTestGrid(3));
    document.getElementById('testGrid4Btn').addEventListener('click', () => handleLoadTestGrid(4));

    // Clear Grid button
    document.getElementById('clearGridBtn').addEventListener('click', handleClearGrid);
}

/**
 * Handle Generate Grid button click
 */
async function handleGenerateGrid() {
    try {
        updateStatus('Generating grid...', 'running');

        // Get values from form
        const width = parseInt(document.getElementById('gridWidth').value);
        const height = parseInt(document.getElementById('gridHeight').value);
        const numStores = parseInt(document.getElementById('numStores').value);
        const numPackages = parseInt(document.getElementById('numPackages').value);

        // Validate inputs
        if (width < 3 || width > 20 || height < 3 || height > 20) {
            throw new Error('Grid dimensions must be between 3 and 20');
        }

        // Call API
        currentGridData = await apiService.generateGrid(width, height, numStores, numPackages);

        // Render grid
        gridRenderer.render(currentGridData);

        updateStatus('✅ Grid generated successfully', 'success');
        
        // Clear previous results
        clearResults();

    } catch (error) {
        console.error('Error:', error);
        updateStatus('❌ Error generating grid: ' + error.message, 'error');
        alert('Failed to generate grid!\n\n' + error.message);
    }
}

/**
 * Handle Run Search button click
 */
async function handleRunSearch() {
    if (!currentGridData) {
        alert('Please generate a grid first!');
        return;
    }

    try {
        updateStatus('Running search algorithm...', 'running');

        // Get selected algorithm
        const strategy = document.getElementById('algorithm').value;

        // For simplicity, search from first store to first customer
        const storeIndex = 0;
        const customerIndex = 0;

        const startTime = performance.now();

        // Call API
        const result = await apiService.runSearch(
            currentGridData,
            strategy,
            storeIndex,
            customerIndex
        );

        const endTime = performance.now();
        const executionTime = Math.round(endTime - startTime);

        // Display results
        displayResults(result, executionTime);

        // Animate path
        if (result.path && result.path.length > 0) {
            const startPoint = currentGridData.stores[storeIndex];
            await pathAnimator.animate(result.path, startPoint, currentGridData);
        }

        updateStatus('✅ Search completed successfully', 'success');

    } catch (error) {
        console.error('Error:', error);
        updateStatus('❌ Error running search: ' + error.message, 'error');
        alert('Failed to run search!\n\n' + error.message);
    }
}

/**
 * Display search results
 */
function displayResults(result, executionTime) {
    // Update statistics
    document.getElementById('nodesExpanded').textContent = result.nodesExpanded || 0;
    document.getElementById('pathCost').textContent = result.cost || 0;
    document.getElementById('execTime').textContent = executionTime + 'ms';

    // Display path
    if (result.path && result.path.length > 0) {
        const pathText = result.path.join(' → ');
        document.getElementById('pathDisplay').textContent = 
            `Path (${result.path.length} steps):\n${pathText}\n\nCost: ${result.cost}\nNodes Expanded: ${result.nodesExpanded}`;
    } else {
        document.getElementById('pathDisplay').textContent = 'No path found';
    }

    // Show search visualization section
    if (result.treeData && result.treeData.length > 0) {
        const vizSection = document.getElementById('searchViz');
        vizSection.style.display = 'block';

        // Display tree visualization
        visualizeSearchTree(result.treeData);

        // Display depth chart
        visualizeDepthChart(result.treeData);

        // Setup explored nodes if available
        if (result.exploredPositions) {
            document.getElementById('exploredCount').textContent =
                `${result.exploredPositions.length} nodes explored`;

            let showingExplored = false;
            document.getElementById('toggleExplored').onclick = () => {
                showingExplored = !showingExplored;
                if (showingExplored) {
                    highlightExploredNodes(result.exploredPositions);
                    document.getElementById('toggleExplored').textContent = 'Hide from Grid';
                } else {
                    clearExploredNodes();
                    document.getElementById('toggleExplored').textContent = 'Show on Grid';
                }
            };
        }
    }
}

/**
 * Clear previous results
 */
function clearResults() {
    document.getElementById('nodesExpanded').textContent = '-';
    document.getElementById('pathCost').textContent = '-';
    document.getElementById('execTime').textContent = '-';
    document.getElementById('pathDisplay').textContent = 'No path yet';
}

/**
 * Clear grid visualization
 */
function handleClearGrid() {
    // Stop any ongoing animations
    pathAnimator.isAnimating = false;
    pathAnimator.activeTrucks.clear();
    
    // Restore all cells to original state
    document.querySelectorAll('.cell').forEach(cell => {
        // Remove all animation/visualization classes
        cell.classList.remove('path', 'truck', 'explored');
        // Remove truck data attributes
        cell.removeAttribute('data-truck-id');
        // Remove truck number overlays
        const truckNumber = cell.querySelector('.truck-number');
        if (truckNumber) {
            truckNumber.remove();
        }
        
        // Get coordinate label before clearing
        const coord = cell.querySelector('.coord');
        const coordText = coord ? coord.textContent : null;
        
        // Restore original text content (main emoji/text)
        const originalText = cell.dataset.originalText;
        if (originalText) {
            // Clear all content first
            cell.textContent = '';
            // Add back the main content
            cell.textContent = originalText;
        }
        
        // Restore coordinate label if it existed
        if (coordText) {
            const coordSpan = document.createElement('span');
            coordSpan.className = 'coord';
            coordSpan.textContent = coordText;
            cell.appendChild(coordSpan);
        } else {
            // Ensure coordinate label exists
            const x = cell.dataset.x;
            const y = cell.dataset.y;
            if (x !== undefined && y !== undefined) {
                const coordSpan = document.createElement('span');
                coordSpan.className = 'coord';
                coordSpan.textContent = `${x},${y}`;
                cell.appendChild(coordSpan);
            }
        }
        
        // Reset any inline styles that might affect size
        cell.style.fontSize = '';
        cell.style.transform = '';
    });
    
    // Clear explored nodes
    clearExploredNodes();
    
    // Clear results
    clearResults();
    
    // Hide search visualization
    const vizSection = document.getElementById('searchViz');
    if (vizSection) {
        vizSection.style.display = 'none';
    }
    
    // Reset status
    updateStatus('Grid cleared', 'success');
    
    // Clear tree visualization if exists
    const treeContainer = document.getElementById('treeVisualization');
    if (treeContainer) {
        treeContainer.innerHTML = '';
    }
}

/**
 * Update status message
 */
function updateStatus(message, type = '') {
    const statusElement = document.getElementById('status');
    statusElement.textContent = message;
    
    // Remove old classes
    statusElement.classList.remove('running', 'success', 'error');
    
    // Add new class
    if (type) {
        statusElement.classList.add(type);
    }
}

/**
 * Handle Run Multi-Truck button click
 */
async function handleRunMultiTruck() {
    if (!currentGridData) {
        alert('Please generate a grid first!');
        return;
    }

    try {
        updateStatus('Running multi-truck search...', 'running');

        // Number of trucks equals number of stores (one truck per store)
        const numTrucks = currentGridData.stores.length;

        // Get selected algorithm
        const strategy = document.getElementById('algorithm').value;

        const startTime = performance.now();

        // Call API
        const result = await apiService.runMultiTruckSearch(currentGridData, numTrucks, strategy);

        const endTime = performance.now();
        const executionTime = Math.round(endTime - startTime);

        // Display results (this will also trigger concurrent animation)
        await displayMultiTruckResults(result, executionTime);

        updateStatus('✅ Multi-truck search completed', 'success');

    } catch (error) {
        console.error('Error:', error);
        updateStatus('❌ Error running multi-truck search: ' + error.message, 'error');
        alert('Failed to run multi-truck search!\n\n' + error.message);
    }
}

/**
 * Display multi-truck search results and animate trucks concurrently
 */
async function displayMultiTruckResults(result, executionTime) {
    // Update statistics
    document.getElementById('nodesExpanded').textContent = result.nodesExpanded || 0;
    document.getElementById('pathCost').textContent = result.totalCost || result.cost || 0;
    document.getElementById('execTime').textContent = executionTime + 'ms';

    // Check if solution was found
    if (!result.success || !result.truckPaths || result.truckPaths.length === 0) {
        document.getElementById('pathDisplay').textContent = `No solution found\n\nNodes Expanded: ${result.nodesExpanded}\n${result.message || ''}`;
        return;
    }

    // Display truck paths
    let pathText = `Multi-Truck Solution (${result.numTrucks || result.truckPaths.length} trucks):\n\n`;
    
    // Show selected strategy info if AUTO was used
    const strategyNames = {
        'BF': 'Breadth-First Search',
        'DF': 'Depth-First Search',
        'ID': 'Iterative Deepening',
        'UC': 'Uniform Cost Search',
        'GR1': 'Greedy (Heuristic 1)',
        'GR2': 'Greedy (Heuristic 2)',
        'AS1': 'A* (Heuristic 1)',
        'AS2': 'A* (Heuristic 2)'
    };
    
    if (result.selectedStrategies) {
        // Per-truck strategies (AUTO_PER_TRUCK)
        pathText += `🤖 Selected Strategies Per Truck:\n`;
        for (const [truckIdx, strategy] of Object.entries(result.selectedStrategies)) {
            const strategyName = strategyNames[strategy] || strategy;
            pathText += `  Truck ${parseInt(truckIdx) + 1}: ${strategyName} (${strategy})\n`;
        }
        pathText += `\n`;
    } else if (result.selectedStrategy) {
        // Single strategy (AUTO)
        const strategyName = strategyNames[result.selectedStrategy] || result.selectedStrategy;
        pathText += `🤖 Selected Strategy: ${strategyName} (${result.selectedStrategy})\n`;
    }
    
    pathText += `Total Cost: ${result.totalCost || result.cost}\n`;
    pathText += `Nodes Expanded: ${result.nodesExpanded}\n\n`;

    result.truckPaths.forEach((truckPath, idx) => {
        pathText += `🚚 Truck ${idx + 1}:\n`;
        pathText += `  Home: Store ${truckPath.homeIndex}\n`;
        if (truckPath.customerIndices && truckPath.customerIndices.length > 0) {
            pathText += `  Delivers to: Customer ${truckPath.customerIndices.join(', ')}\n`;
        } else if (truckPath.customerIndex !== undefined) {
            pathText += `  Delivers to: Customer ${truckPath.customerIndex}\n`;
        }
        pathText += `  Path: ${truckPath.path.join(' → ')}\n`;
        pathText += `  Cost: ${truckPath.cost}\n\n`;
    });

    // Visualize all truck paths on grid
    gridRenderer.render(currentGridData);
    
    // Animate trucks concurrently
    if (result.truckPaths && result.truckPaths.length > 0) {
        await pathAnimator.animateMultiTruck(result.truckPaths, currentGridData);
    } else {
        // Fallback to static visualization if animation fails
        visualizeMultiTruckPaths(result.truckPaths);
    }

    document.getElementById('pathDisplay').textContent = pathText;
}

/**
 * Visualize multiple truck paths on the grid
 */
function visualizeMultiTruckPaths(truckPaths) {
    const colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6'];

    truckPaths.forEach((truckPath, idx) => {
        const color = colors[idx % colors.length];
        
        truckPath.path.forEach(pointStr => {
            const [x, y] = pointStr.split(',').map(Number);
            const cell = document.querySelector(`.cell[data-x="${x}"][data-y="${y}"]`);
            
            if (cell && !cell.classList.contains('store') && !cell.classList.contains('customer')) {
                cell.classList.add('path');
                cell.style.backgroundColor = color;
                cell.textContent = `T${idx + 1}`;
            }
        });
    });
}

/**
 * Handle Load Test Grid button click
 */
async function handleLoadTestGrid(gridIndex) {
    try {
        updateStatus(`Loading test grid ${gridIndex}...`, 'running');

        // Call API
        const response = await fetch(`${apiService.API_BASE_URL}/testgrid/${gridIndex}`);

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        currentGridData = data.gridData;

        // Render grid
        gridRenderer.render(currentGridData);

        // Show expected solution
        document.getElementById('expectedSolution').style.display = 'block';
        document.getElementById('solutionText').textContent = data.expectedSolution;

        updateStatus(`✅ Test grid ${gridIndex} loaded`, 'success');

        // Clear previous results
        clearResults();

    } catch (error) {
        console.error('Error:', error);
        updateStatus('❌ Error loading test grid: ' + error.message, 'error');
        alert('Failed to load test grid!\n\n' + error.message);
    }
}

/**
 * Display comprehensive search visualization
 */
function displaySearchVisualization(result) {
    const vizSection = document.getElementById('searchViz');
    vizSection.style.display = 'block';

    // 1. Show explored nodes count
    if (result.exploredPositions) {
        document.getElementById('exploredCount').textContent =
            `${result.exploredPositions.length} nodes explored`;

        // Setup toggle button
        let showingExplored = false;
        document.getElementById('toggleExplored').onclick = () => {
            showingExplored = !showingExplored;
            if (showingExplored) {
                highlightExploredNodes(result.exploredPositions);
                document.getElementById('toggleExplored').textContent = 'Hide from Grid';
            } else {
                clearExploredNodes();
                document.getElementById('toggleExplored').textContent = 'Show on Grid';
            }
        };
    }

    // 2. Visualize search tree
    if (result.treeData) {
        visualizeSearchTree(result.treeData);
        visualizeDepthChart(result.treeData);
    }
}

/**
 * Display search tree in text format
 */
function displaySearchTree(result) {
    // Get or create tree display container
    let treeDisplay = document.getElementById('treeDisplay');
    if (!treeDisplay) {
        // Create tree display if it doesn't exist
        const resultsSection = document.querySelector('.results-section');
        if (resultsSection) {
            treeDisplay = document.createElement('div');
            treeDisplay.id = 'treeDisplay';
            treeDisplay.style.cssText = 'margin-top: 20px; padding: 15px; background: #f5f5f5; border-radius: 8px; font-family: monospace;';
            resultsSection.appendChild(treeDisplay);
        }
    }

    if (!treeDisplay) return;

    // Build simple tree visualization
    let treeHtml = '<h3>Search Tree</h3>';

    if (result.treeData && result.treeData.length > 0) {
        treeHtml += '<div class="tree-stats" style="margin-bottom: 15px;">';
        treeHtml += `<p><strong>Total Nodes:</strong> ${result.nodesExpanded || result.treeData.length}</p>`;
        treeHtml += `<p><strong>Path Length:</strong> ${result.path ? result.path.length : 0}</p>`;
        treeHtml += `<p><strong>Cost:</strong> ${result.cost}</p>`;
        treeHtml += '</div>';

        // Group by depth
        const byDepth = {};
        result.treeData.forEach(node => {
            const depth = node.depth || 0;
            if (!byDepth[depth]) byDepth[depth] = [];
            byDepth[depth].push(node);
        });

        treeHtml += '<div class="tree-structure" style="white-space: pre; font-size: 12px; overflow-x: auto;">';
        treeHtml += 'Root: ' + (result.path && result.path.length > 0 ? result.path[0] : 'START') + '\n';

        const maxDepth = Math.max(...Object.keys(byDepth).map(Number));
        for (let d = 1; d <= Math.min(maxDepth, 8); d++) {
            if (byDepth[d] && byDepth[d].length > 0) {
                const indent = '  '.repeat(d);
                byDepth[d].slice(0, 15).forEach((node, idx) => {
                    const pos = node.position ? `(${node.position.x},${node.position.y})` : '';
                    const action = node.action ? node.action : '';
                    const cost = node.cost !== undefined ? ` [cost:${node.cost}]` : '';
                    treeHtml += `${indent}└─ ${pos} ${action}${cost}\n`;
                });
                if (byDepth[d].length > 15) {
                    treeHtml += `${indent}   ... ${byDepth[d].length - 15} more nodes\n`;
                }
            }
        }
        if (maxDepth > 8) {
            treeHtml += `\n... and ${maxDepth - 8} more depth levels\n`;
        }
        treeHtml += '</div>';
    } else if (result.path && result.path.length > 0) {
        // Fallback: show path as simple tree
        treeHtml += '<div class="tree-stats" style="margin-bottom: 15px;">';
        treeHtml += `<p><strong>Path Length:</strong> ${result.path.length}</p>`;
        treeHtml += `<p><strong>Cost:</strong> ${result.cost}</p>`;
        treeHtml += `<p><strong>Nodes Expanded:</strong> ${result.nodesExpanded}</p>`;
        treeHtml += '</div>';

        treeHtml += '<div class="tree-structure" style="white-space: pre; font-size: 12px;">';
        treeHtml += 'Path:\n';
        result.path.forEach((step, i) => {
            const indent = '  '.repeat(i);
            treeHtml += `${indent}└─ ${step}\n`;
        });
        treeHtml += '</div>';
    } else {
        treeHtml += '<p>No tree data available</p>';
    }

    treeDisplay.innerHTML = treeHtml;
}

/**
 * Highlight explored nodes on grid
 */
function highlightExploredNodes(positions) {
    clearExploredNodes(); // Clear first

    positions.forEach((pos, index) => {
        setTimeout(() => {
            const cell = document.querySelector(`.cell[data-x="${pos.x}"][data-y="${pos.y}"]`);
            if (cell && !cell.classList.contains('store') && !cell.classList.contains('customer')) {
                cell.classList.add('explored');
            }
        }, index * 50); // Animate with delay
    });
}

/**
 * Clear explored highlighting
 */
function clearExploredNodes() {
    document.querySelectorAll('.cell.explored').forEach(cell => {
        cell.classList.remove('explored');
    });
}

/**
 * Visualize search tree structure
 */
function visualizeSearchTree(treeData) {
    const container = document.getElementById('treeVisualization');
    container.innerHTML = '';

    // Group by depth
    const byDepth = {};
    treeData.forEach(node => {
        const depth = node.depth || 0;
        if (!byDepth[depth]) byDepth[depth] = [];
        byDepth[depth].push(node);
    });

    // Display tree with better formatting
    let html = '<div class="tree-display">';
    html += `<div class="tree-summary"><strong>Total Nodes in Tree:</strong> ${treeData.length}</div>`;

    const maxDepthToShow = 8; // Show up to 8 levels
    const maxDepth = Math.max(...Object.keys(byDepth).map(Number));

    for (let d = 0; d <= Math.min(maxDepthToShow, maxDepth); d++) {
        if (byDepth[d]) {
            html += `<div class="depth-level">`;
            html += `<div class="depth-label" style="font-weight: bold; color: #667eea; margin: 15px 0 5px 0;">`;
            html += `📊 Depth ${d}: ${byDepth[d].length} node${byDepth[d].length > 1 ? 's' : ''}`;
            html += `</div>`;

            // Show nodes at this depth
            const nodesToShow = Math.min(20, byDepth[d].length);
            byDepth[d].slice(0, nodesToShow).forEach((node, idx) => {
                const indent = '  '.repeat(d);
                const pos = node.position ? `(${node.position.x},${node.position.y})` : '';
                const action = node.action ? ` via <span class="action">${node.action}</span>` : '';
                const cost = node.cost !== undefined && node.cost !== 2147483647 ? ` cost:<span class="cost">${node.cost}</span>` : '';
                const parent = node.parent ? ` parent:(${node.parent.x},${node.parent.y})` : '';

                html += `<div class="tree-node" style="font-family: monospace; padding: 3px 0; margin-left: ${d * 20}px;">`;
                html += `${indent}${d > 0 ? '└─ ' : '🌳 '}<span class="node-pos" style="color: #333; font-weight: 500;">${pos}</span>${action}${cost}${parent}`;
                html += `</div>`;
            });

            if (byDepth[d].length > nodesToShow) {
                html += `<div style="color: #999; margin-left: ${d * 20 + 20}px; font-style: italic;">`;
                html += `... and ${byDepth[d].length - nodesToShow} more nodes at this depth`;
                html += `</div>`;
            }
            html += `</div>`;
        }
    }

    if (maxDepth > maxDepthToShow) {
        html += `<div style="color: #999; margin-top: 15px; font-style: italic;">`;
        html += `... ${maxDepth - maxDepthToShow} more depth level(s) not shown`;
        html += `</div>`;
    }

    html += '</div>';

    // Add CSS inline for styling
    html += `<style>
        .tree-display { background: #f9f9f9; padding: 15px; border-radius: 8px; margin-top: 10px; }
        .tree-summary { background: #667eea; color: white; padding: 10px; border-radius: 5px; margin-bottom: 15px; }
        .depth-level { margin-bottom: 10px; }
        .tree-node { line-height: 1.6; }
        .action { color: #e74c3c; font-weight: 600; }
        .cost { color: #27ae60; font-weight: 600; }
        .node-pos { background: #ffe5e5; padding: 2px 6px; border-radius: 3px; }
    </style>`;

    container.innerHTML = html;
}

/**
 * Visualize nodes by depth chart
 */
function visualizeDepthChart(treeData) {
    const canvas = document.getElementById('depthChart');
    const ctx = canvas.getContext('2d');

    // Group by depth
    const byDepth = {};
    treeData.forEach(node => {
        const depth = node.depth || 0;
        byDepth[depth] = (byDepth[depth] || 0) + 1;
    });

    // Prepare data
    const depths = Object.keys(byDepth).map(Number).sort((a, b) => a - b);
    const counts = depths.map(d => byDepth[d]);
    const maxCount = Math.max(...counts);

    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Draw bars
    const barWidth = canvas.width / depths.length;
    const scale = (canvas.height - 40) / maxCount;

    depths.forEach((depth, i) => {
        const count = counts[i];
        const barHeight = count * scale;
        const x = i * barWidth;
        const y = canvas.height - barHeight - 20;

        // Draw bar
        ctx.fillStyle = '#667eea';
        ctx.fillRect(x + 5, y, barWidth - 10, barHeight);

        // Draw label
        ctx.fillStyle = '#333';
        ctx.font = '12px Arial';
        ctx.textAlign = 'center';
        ctx.fillText(`D${depth}`, x + barWidth / 2, canvas.height - 5);
        ctx.fillText(count, x + barWidth / 2, y - 5);
    });
}