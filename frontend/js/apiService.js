// API Configuration
// Supports both Java backend (port 8080) and Python backend (port 5000)
let API_BASE_URL = 'http://localhost:8080/api';  // Default to Java backend

// API Service Object
const apiService = {

    API_BASE_URL: API_BASE_URL,

    /**
     * Set the backend URL dynamically
     */
    setBackendUrl(port) {
        API_BASE_URL = `http://localhost:${port}/api`;
        this.API_BASE_URL = API_BASE_URL;
        console.log('Backend URL changed to:', API_BASE_URL);
    },

    /**
     * Auto-detect which backend is running
     */
    async detectBackend() {
        // Try Python backend first (port 5000)
        try {
            const response = await fetch('http://localhost:5000/api/health', {
                method: 'GET',
                timeout: 2000
            });
            if (response.ok) {
                this.setBackendUrl(5000);
                console.log('Detected Python backend');
                return 'python';
            }
        } catch (e) {
            // Python backend not available
        }

        // Try Java backend (port 8080)
        try {
            const response = await fetch('http://localhost:8080/api/health', {
                method: 'GET',
                timeout: 2000
            });
            if (response.ok) {
                this.setBackendUrl(8080);
                console.log('Detected Java backend');
                return 'java';
            }
        } catch (e) {
            // Java backend not available
        }

        console.warn('No backend detected on ports 5000 or 8080');
        return null;
    },

    /**
     * Generate a random grid
     */
    async generateGrid(width, height, numStores, numPackages) {
        try {
            const response = await fetch(`${API_BASE_URL}/generate`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    m: width,
                    n: height,
                    numStores: numStores,
                    numPackages: numPackages
                })
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            console.log('Grid generated:', data);
            return data;

        } catch (error) {
            console.error('Error generating grid:', error);
            throw error;
        }
    },

    /**
     * Run search algorithm
     */
    async runSearch(gridData, strategy, storeIndex, customerIndex) {
        try {
            const response = await fetch(`${API_BASE_URL}/search`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    gridData: gridData,
                    strategy: strategy,
                    storeIndex: storeIndex,
                    customerIndex: customerIndex
                })
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            console.log('Search completed:', data);
            return data;

        } catch (error) {
            console.error('Error running search:', error);
            throw error;
        }
    },

    /**
     * Run multi-truck search algorithm
     */
    async runMultiTruckSearch(gridData, numTrucks, strategy) {
        try {
            const response = await fetch(`${API_BASE_URL}/multi-search`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    gridData: gridData,
                    numTrucks: numTrucks,
                    strategy: strategy
                })
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            console.log('Multi-truck search completed:', data);
            return data;

        } catch (error) {
            console.error('Error running multi-truck search:', error);
            throw error;
        }
    },

    /**
     * Health check - test if backend is running
     */
    async healthCheck() {
        try {
            const response = await fetch(`${API_BASE_URL}/health`, {
                method: 'GET'
            });

            if (!response.ok) {
                throw new Error('Backend not responding');
            }

            const data = await response.json();
            console.log('Backend status:', data);
            return true;

        } catch (error) {
            console.error('Backend health check failed:', error);
            return false;
        }
    }
};