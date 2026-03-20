document.getElementById('profileForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const profile = {
        name: document.getElementById('name').value,
        percentage: parseFloat(document.getElementById('percentage').value),
        income: parseFloat(document.getElementById('income').value),
        category: document.getElementById('category').value,
        field: document.getElementById('field').value
    };
    
    document.getElementById('loading').style.display = 'block';
    document.getElementById('results').style.display = 'none';
    
    try {
        const response = await fetch('/api/recommend', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(profile)
        });
        
        const data = await response.json();
        document.getElementById('loading').style.display = 'none';
        displayRecommendations(data.recommendations);
        
    } catch (error) {
        console.error('Error:', error);
        document.getElementById('loading').style.display = 'none';
        alert('Something went wrong. Please try again.');
    }
});

function displayRecommendations(recommendations) {
    const container = document.getElementById('recommendationsList');
    const resultsSection = document.getElementById('results');
    
    if (recommendations.length === 0) {
        container.innerHTML = `
            <div class="scholarship-card">
                <p>No scholarships found matching your profile. Try adjusting your criteria.</p>
            </div>
        `;
        resultsSection.style.display = 'block';
        return;
    }
    
    let html = '';
    
    recommendations.forEach(scholarship => {
        html += `
            <div class="scholarship-card">
                <div class="score-badge">${scholarship.score}% Match</div>
                <h3>${scholarship.name}</h3>
                <div class="provider">🏢 ${scholarship.provider}</div>
                <div class="amount">💰 ${scholarship.amount}</div>
                <div class="deadline">📅 Deadline: ${scholarship.deadline}</div>
                <div class="reasons">
                    <strong>Why this scholarship:</strong>
                    ${scholarship.reasons.map(reason => `<p>${reason}</p>`).join('')}
                </div>
            </div>
        `;
    });
    
    container.innerHTML = html;
    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}