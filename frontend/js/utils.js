// Utility functions

/**
 * Format number with commas
 */
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

/**
 * Get algorithm name from code
 */
function getAlgorithmName(code) {
    const names = {
        'BF': 'Breadth-First Search',
        'DF': 'Depth-First Search',
        'ID': 'Iterative Deepening',
        'UC': 'Uniform Cost Search',
        'GR1': 'Greedy Search (Heuristic 1)',
        'GR2': 'Greedy Search (Heuristic 2)',
        'AS1': 'A* Search (Heuristic 1)',
        'AS2': 'A* Search (Heuristic 2)'
    };
    return names[code] || code;
}

/**
 * Calculate Manhattan distance
 */
function manhattanDistance(p1, p2) {
    return Math.abs(p1.x - p2.x) + Math.abs(p1.y - p2.y);
}

/**
 * Deep clone object
 */
function deepClone(obj) {
    return JSON.parse(JSON.stringify(obj));
}

/**
 * Log with timestamp
 */
function log(message) {
    const timestamp = new Date().toLocaleTimeString();
    console.log(`[${timestamp}] ${message}`);
}