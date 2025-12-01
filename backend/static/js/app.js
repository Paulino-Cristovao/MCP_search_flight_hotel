document.getElementById('searchForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const submitBtn = document.getElementById('submitBtn');
    const btnText = document.getElementById('btnText');
    const btnLoader = document.getElementById('btnLoader');
    const activityLog = document.getElementById('activityLog');
    const logContent = document.getElementById('logContent');
    const reportSection = document.getElementById('reportSection');
    const reportContent = document.getElementById('reportContent');

    // Disable button and show loader
    submitBtn.disabled = true;
    btnText.classList.add('hidden');
    btnLoader.classList.remove('hidden');

    // Clear previous results
    logContent.innerHTML = '';
    reportContent.innerHTML = '';
    activityLog.classList.remove('hidden');
    reportSection.classList.add('hidden');

    // Gather form data
    const data = {
        origin: document.getElementById('origin').value,
        destinations: [document.getElementById('destination').value],
        departureDate: document.getElementById('departureDate').value,
        returnDate: document.getElementById('returnDate').value || null,
        travelers: parseInt(document.getElementById('travelers').value)
    };

    try {
        const response = await fetch('/research', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        if (!response.ok) {
            throw new Error('Failed to start research');
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder();

        while (true) {
            const { done, value } = await reader.read();
            if (done) break;

            const chunk = decoder.decode(value);
            const lines = chunk.split('\n');

            for (const line of lines) {
                if (line.startsWith('data: ')) {
                    try {
                        const eventData = JSON.parse(line.slice(6));

                        if (eventData.type === 'log') {
                            const logEntry = document.createElement('div');
                            logEntry.className = 'log-entry';
                            logEntry.innerHTML = `<span class="text-gray-400">[${new Date().toLocaleTimeString()}]</span> ${eventData.content}`;
                            logContent.appendChild(logEntry);
                            logContent.scrollTop = logContent.scrollHeight;
                        } else if (eventData.type === 'report') {
                            try {
                                // eventData.content is already a JSON string from the server
                                const reportData = JSON.parse(eventData.content);

                                console.log('Report data received:', reportData);

                                let html = '';

                                // Summary
                                if (reportData.summary) {
                                    html += `<div class="mb-6 p-4 bg-white/10 rounded-lg"><p class="text-white">${reportData.summary}</p></div>`;
                                }

                                // Flights
                                if (reportData.flights && Array.isArray(reportData.flights) && reportData.flights.length > 0) {
                                    html += '<h2 class="text-2xl font-bold text-white mb-4">✈️ Flight Options</h2>';
                                    reportData.flights.forEach(flight => {
                                        try {
                                            html += renderFlightCard(flight);
                                        } catch (err) {
                                            console.error('Error rendering flight card:', err, flight);
                                        }
                                    });
                                }

                                // Hotels
                                if (reportData.hotels && Array.isArray(reportData.hotels) && reportData.hotels.length > 0) {
                                    html += '<h2 class="text-2xl font-bold text-white mb-4 mt-8">🏨 Hotel Options</h2>';
                                    reportData.hotels.forEach(hotel => {
                                        try {
                                            html += renderHotelCard(hotel);
                                        } catch (err) {
                                            console.error('Error rendering hotel card:', err, hotel);
                                        }
                                    });
                                }

                                // Transport
                                if (reportData.transport && Array.isArray(reportData.transport) && reportData.transport.length > 0) {
                                    html += '<h2 class="text-2xl font-bold text-white mb-4 mt-8">🚆 Ground Transport</h2>';
                                    reportData.transport.forEach(transport => {
                                        try {
                                            html += renderTransportCard(transport);
                                        } catch (err) {
                                            console.error('Error rendering transport card:', err, transport);
                                        }
                                    });
                                }

                                reportContent.innerHTML = html;
                                reportSection.classList.remove('hidden');
                                reportSection.classList.remove('animate-fade-in'); // Remove animation to prevent opacity issues
                                reportSection.style.display = 'block';
                                reportSection.style.opacity = '1';
                                reportSection.style.visibility = 'visible';
                                console.log('Report rendered and section shown with forced visibility');

                                reportContent.innerHTML = html;
                                reportSection.classList.remove('hidden');
                                reportSection.classList.remove('hidden');
                            } catch (e) {
                                console.error('Error parsing report:', e, 'Content:', eventData.content);
                                // Fallback to markdown if JSON parsing fails
                                if (typeof marked !== 'undefined') {
                                    reportContent.innerHTML = marked.parse(eventData.content);
                                } else {
                                    reportContent.innerHTML = `<pre class="whitespace-pre-wrap">${eventData.content}</pre>`;
                                }
                                reportSection.classList.remove('hidden');
                            }
                        } else if (eventData.type === 'error') {
                            const errorEntry = document.createElement('div');
                            errorEntry.className = 'log-entry text-red-400';
                            errorEntry.innerHTML = `<span class="text-gray-400">[${new Date().toLocaleTimeString()}]</span> ❌ Error: ${eventData.content}`;
                            logContent.appendChild(errorEntry);
                        }
                    } catch (e) {
                        console.error('Error parsing event:', e);
                    }
                }
            }
        }
    } catch (error) {
        console.error('Error:', error);
        const errorEntry = document.createElement('div');
        errorEntry.className = 'log-entry text-red-400';
        errorEntry.innerHTML = `<span class="text-gray-400">[${new Date().toLocaleTimeString()}]</span> ❌ Failed to complete research: ${error.message}`;
        logContent.appendChild(errorEntry);
    } finally {
        // Re-enable button
        submitBtn.disabled = false;
        btnText.classList.remove('hidden');
        btnLoader.classList.add('hidden');
    }
});

// Render flight card
function renderFlightCard(flight) {
    const sourceBadge = flight.source ? `<span class="inline-block px-2 py-1 text-xs bg-purple-500/30 rounded text-purple-200 ml-2">${flight.source}</span>` : '';

    return `
        <div class="result-card">
            <div class="flex justify-between items-start mb-3">
                <div>
                    <div class="provider-name">✈️ ${flight.airline || flight.title || 'Unknown Airline'}${sourceBadge}</div>
                    <div class="text-sm text-purple-200 mt-1">${flight.stops !== undefined ? (flight.stops === 0 ? 'Direct' : `${flight.stops} stop(s)`) : ''}</div>
                </div>
                <div class="text-right">
                    <div class="price-tag">${flight.currency || '€'}${flight.price || 'N/A'}</div>
                    ${flight.duration ? `<div class="text-sm text-purple-200">${flight.duration}</div>` : ''}
                </div>
            </div>
            ${flight.departureTime && flight.arrivalTime ? `
                <div class="detail-row">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
                    <span>${flight.departureTime} → ${flight.arrivalTime}</span>
                </div>
            ` : ''}
            ${flight.bookingLink || flight.url ? `
                <a href="${flight.bookingLink || flight.url}" target="_blank" class="inline-block mt-3 px-4 py-2 bg-purple-600 hover:bg-purple-700 rounded-lg text-white text-sm font-medium transition">
                    View Details →
                </a>
            ` : ''}
        </div>
    `;
}

// Render hotel card
function renderHotelCard(hotel) {
    const sourceBadge = hotel.source ? `<span class="inline-block px-2 py-1 text-xs bg-blue-500/30 rounded text-blue-200 ml-2">${hotel.source}</span>` : '';

    return `
        <div class="result-card">
            <div class="flex justify-between items-start mb-3">
                <div>
                    <div class="provider-name">🏨 ${hotel.name || hotel.title || 'Unknown Hotel'}${sourceBadge}</div>
                    ${hotel.location ? `<div class="text-sm text-purple-200 mt-1">📍 ${hotel.location}</div>` : ''}
                    ${hotel.rating ? `
                        <div class="flex items-center gap-1 mt-2">
                            <span class="text-yellow-400">⭐</span>
                            <span class="text-white font-medium">${hotel.rating}</span>
                        </div>
                    ` : ''}
                </div>
                <div class="text-right">
                    <div class="price-tag">${hotel.currency || '€'}${hotel.price || 'N/A'}</div>
                    <div class="text-sm text-purple-200">per night</div>
                </div>
            </div>
            ${hotel.bookingLink || hotel.url ? `
                <a href="${hotel.bookingLink || hotel.url}" target="_blank" class="inline-block mt-3 px-4 py-2 bg-purple-600 hover:bg-purple-700 rounded-lg text-white text-sm font-medium transition">
                    View Details →
                </a>
            ` : ''}
        </div>
    `;
}

// Render transport card
function renderTransportCard(transport) {
    return `
        <div class="result-card">
            <div class="flex justify-between items-start mb-3">
                <div>
                    <div class="provider-name">${transport.type === 'train' ? '🚆' : '🚌'} ${transport.provider || transport.title || 'Unknown Provider'}</div>
                    <div class="text-sm text-purple-200 mt-1">${transport.type || 'Transport'}</div>
                </div>
                <div class="text-right">
                    <div class="price-tag">${transport.currency || '€'}${transport.price || 'N/A'}</div>
                    ${transport.duration ? `<div class="text-sm text-purple-200">${transport.duration}</div>` : ''}
                </div>
            </div>
            ${transport.departureTime && transport.arrivalTime ? `
                <div class="detail-row">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
                    <span>${transport.departureTime} → ${transport.arrivalTime}</span>
                </div>
            ` : ''}
            ${transport.bookingLink || transport.url ? `
                <a href="${transport.bookingLink || transport.url}" target="_blank" class="inline-block mt-3 px-4 py-2 bg-purple-600 hover:bg-purple-700 rounded-lg text-white text-sm font-medium transition">
                    View Details →
                </a>
            ` : ''}
        </div>
    `;
}

// Simple markdown parser (basic implementation)
const marked = {
    parse: (text) => {
        return text
            .replace(/^### (.*$)/gim, '<h3 class="text-xl font-bold mt-4 mb-2">$1</h3>')
            .replace(/^## (.*$)/gim, '<h2 class="text-2xl font-bold mt-6 mb-3">$1</h2>')
            .replace(/^# (.*$)/gim, '<h1 class="text-3xl font-bold mt-8 mb-4">$1</h1>')
            .replace(/\*\*(.*?)\*\*/g, '<strong class="font-bold">$1</strong>')
            .replace(/\*(.*?)\*/g, '<em class="italic">$1</em>')
            .replace(/\n\n/g, '</p><p class="mb-4">')
            .replace(/^- (.*$)/gim, '<li class="ml-4">$1</li>')
            .replace(/(<li.*<\/li>)/s, '<ul class="list-disc mb-4">$1</ul>')
            .replace(/^/gm, '<p class="mb-4">')
            .replace(/<\/p><p class="mb-4">$/gm, '');
    }
};
