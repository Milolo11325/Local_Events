const API_URL = 'http://127.0.0.1:8000/api/events';

const container = document.getElementById('events-container');

async function loadEvents() {
    try {
        const response = await fetch(API_URL);
        
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }

        const events = await response.json();
        
        container.innerHTML = '';

        events.forEach(event => {
            const card = document.createElement('div');
            card.className = 'bg-white p-6 rounded-xl shadow-sm border border-gray-100 hover:shadow-lg transition-all duration-300';
            card.innerHTML = `
                <div class="text-xs font-bold tracking-wider text-blue-600 uppercase mb-2">
                    ${event.venue}
                </div>
                <h2 class="text-xl font-bold text-gray-900 mb-3 leading-tight">
                    ${event.title}
                </h2>
                <div class="flex items-center text-gray-500 text-sm font-medium">
                    <svg class="w-4 h-4 mr-2 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"></path>
                    </svg>
                    ${event.date}
                </div>
            `;
            
            container.appendChild(card);
        });

    } catch (error) {
        console.error('Error fetching data:', error);
        container.innerHTML = `
            <div class="col-span-full p-4 bg-red-50 text-red-600 rounded-lg border border-red-200">
                Failed to load events. Make sure your FastAPI server is running on ${API_URL}.
            </div>
        `;
    }
}

loadEvents();