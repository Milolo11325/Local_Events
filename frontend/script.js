const API_URL = 'http://127.0.0.1:8000/api/events';
const container = document.getElementById('events-container');
const sortSelect = document.getElementById('sort-select');
const venueFiltersContainer = document.getElementById('venue-filters');

let allEvents = [];
let currentVenue = 'Wszystko'; 

function formatDate(dateString) {
    
    if (dateString.endsWith('-00')) {
        const tempDate = dateString.replace('-00', '-01');
        const dateObj = new Date(tempDate);
        
        return dateObj.toLocaleDateString('pl-PL', { month: 'long', year: 'numeric' }); 
    }
    
    
    
    const options = { day: 'numeric', month: 'long', year: 'numeric' };
    const dateObj = new Date(dateString);
    return dateObj.toLocaleDateString('pl-PL', options); 
}

async function loadEvents() {
    try {
        const response = await fetch(API_URL);
        if (!response.ok) throw new Error('Network response was not ok');
        
        allEvents = await response.json();
        
        
        generateVenueTabs();
        renderEvents();

    } catch (error) {
        console.error('Error fetching data:', error);
        container.innerHTML = `
            <div class="col-span-full p-4 bg-red-50 text-red-600 rounded-lg border border-red-200">
                Failed to load events.
            </div>
        `;
    }
}


function generateVenueTabs() {
    
    const uniqueVenues = [...new Set(allEvents.map(event => event.venue))];
    
    venueFiltersContainer.innerHTML = '';
    
    
    venueFiltersContainer.appendChild(createTabButton('Wszystko'));
    
    
    uniqueVenues.forEach(venue => {
        venueFiltersContainer.appendChild(createTabButton(venue));
    });
}


function createTabButton(venueName) {
    const btn = document.createElement('button');
    btn.textContent = venueName;
    
    
    const baseClasses = 'px-4 py-2 rounded-full font-semibold text-sm transition-colors border focus:outline-none';
    
    
    if (venueName === currentVenue) {
        btn.className = `${baseClasses} bg-blue-600 text-white border-blue-600`;
    } else {
        btn.className = `${baseClasses} bg-white text-gray-600 border-gray-200 hover:bg-gray-50`;
    }
    
    
    btn.addEventListener('click', () => {
        currentVenue = venueName; 
        updateTabsUI(); 
        renderEvents(); 
    });
    
    return btn;
}


function updateTabsUI() {
    const buttons = venueFiltersContainer.querySelectorAll('button');
    const baseClasses = 'px-4 py-2 rounded-full font-semibold text-sm transition-colors border focus:outline-none';
    
    buttons.forEach(btn => {
        if (btn.textContent === currentVenue) {
            btn.className = `${baseClasses} bg-blue-600 text-white border-blue-600`;
        } else {
            btn.className = `${baseClasses} bg-white text-gray-600 border-gray-200 hover:bg-gray-50`;
        }
    });
}


function renderEvents() {
    
    let filteredEvents = allEvents;
    if (currentVenue !== 'Wszystko') {
        filteredEvents = allEvents.filter(event => event.venue === currentVenue);
    }

    
    const sortValue = sortSelect.value;
    if (sortValue === 'time') {
        filteredEvents.sort((a, b) => a.date.localeCompare(b.date));
    } else if (sortValue === 'alphabetical') {
        filteredEvents.sort((a, b) => a.title.localeCompare(b.title));
    }

    container.innerHTML = '';
    
    
    if (filteredEvents.length === 0) {
        container.innerHTML = '<p class="text-gray-500 italic">No events found for this venue.</p>';
        return;
    }

    
    filteredEvents.forEach(event => {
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
                ${formatDate(event.date)}
            </div>
        `;
        container.appendChild(card);
    });
}


sortSelect.addEventListener('change', renderEvents);


loadEvents();