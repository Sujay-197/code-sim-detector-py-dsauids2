const API_URL = window.location.protocol === 'file:' 
    ? 'http://127.0.0.1:8000/compare' 
    : window.location.origin + '/compare';

const UI = {
    code1: document.getElementById('code1'),
    code2: document.getElementById('code2'),
    compareBtn: document.getElementById('compare-btn'),
    btnText: document.querySelector('.btn-text'),
    spinner: document.getElementById('loading-spinner'),
    resultsPanel: document.getElementById('results-panel'),
    errorToast: document.getElementById('error-toast'),
    errorMessage: document.getElementById('error-message'),
    
    // Score values
    valOutput: document.getElementById('val-output'),
    valAst: document.getElementById('val-ast'),
    valNgram: document.getElementById('val-ngram'),
    valLcs: document.getElementById('val-lcs'),
    valRollingHash: document.getElementById('val-rolling_hash'),
    valFinal: document.getElementById('val-final'),
    
    // Progress bars
    barOutput: document.getElementById('bar-output'),
    barAst: document.getElementById('bar-ast'),
    barNgram: document.getElementById('bar-ngram'),
    barLcs: document.getElementById('bar-lcs'),
    barRollingHash: document.getElementById('bar-rolling_hash'),
    
    // Final circle
    finalCircle: document.getElementById('final-circle')
};

async function compareCode() {
    const code1 = UI.code1.value.trim();
    const code2 = UI.code2.value.trim();

    if (!code1 || !code2) {
        showError("Please enter code in both snippets.");
        return;
    }

    setLoadingState(true);
    hideError();

    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ code1, code2 })
        });

        if (!response.ok) {
            const errText = await response.text();
            throw new Error(`Server returned ${response.status}: ${errText}`);
        }

        const data = await response.json();
        
        if (data.status !== 'success') {
            throw new Error('API returned an error status.');
        }

        renderResults(data);

        // Check if any modules degraded gracefully
        if (Object.keys(data.errors).length > 0) {
            console.warn("Some factors failed:", data.errors);
            showError("Analysis complete, but some factors degraded gracefully. See console.");
        }

    } catch (err) {
        console.error("Comparison error:", err);
        showError(err.message || "Failed to communicate with the server.");
    } finally {
        setLoadingState(false);
    }
}

function setLoadingState(isLoading) {
    UI.code1.disabled = isLoading;
    UI.code2.disabled = isLoading;
    UI.compareBtn.disabled = isLoading;
    
    if (isLoading) {
        UI.btnText.textContent = "Analyzing...";
        UI.spinner.classList.remove('hidden');
        UI.resultsPanel.classList.add('hidden');
        resetBars();
    } else {
        UI.btnText.textContent = "Compare Snippets";
        UI.spinner.classList.add('hidden');
    }
}

function renderResults(data) {
    UI.resultsPanel.classList.remove('hidden');
    
    // Small delay to ensure display:block is applied before transition starts
    setTimeout(() => {
        animateScore('output', data.scores.output);
        animateScore('ast', data.scores.ast);
        animateScore('ngram', data.scores.ngram);
        animateScore('lcs', data.scores.lcs);
        animateScore('rolling_hash', data.scores.rolling_hash);
        
        animateFinalScore(data.final_score);
    }, 50);
}

function animateScore(factor, scoreRaw) {
    const percent = Math.round(scoreRaw * 100);
    
    const valueEl = document.getElementById(`val-${factor}`);
    const barEl = document.getElementById(`bar-${factor}`);
    
    if (valueEl && barEl) {
        valueEl.textContent = `${percent}% Match`;
        barEl.style.width = `${percent}%`;
    }
}

function animateFinalScore(scoreRaw) {
    const percent = Math.round(scoreRaw * 100);
    
    UI.valFinal.textContent = `${percent}%`;
    
    // SVG circle path is 100 units long (from stroke-dasharray="0, 100")
    // By setting it to "percent, 100", we fill up `percent` amount of it.
    UI.finalCircle.setAttribute('stroke-dasharray', `${percent}, 100`);
    
    // Update grade badge
    const gradeBadge = document.getElementById('grade-badge');
    if (gradeBadge) {
        let gradeText = "";
        let gradeClass = "";
        
        if (percent < 10) {
            gradeText = "Highly Independent";
            gradeClass = "grade-independent";
        } else if (percent < 30) {
            gradeText = "Slight Similar";
            gradeClass = "grade-slight";
        } else if (percent < 50) {
            gradeText = "Partially Overlapping";
            gradeClass = "grade-overlapping";
        } else if (percent < 70) {
            gradeText = "Substantially Similar";
            gradeClass = "grade-substantial";
        } else {
            gradeText = "Highly Related";
            gradeClass = "grade-highly-related";
        }
        
        gradeBadge.textContent = gradeText;
        gradeBadge.className = `grade-badge ${gradeClass}`;
    }
}

function resetBars() {
    const factors = ['output', 'ast', 'ngram', 'lcs', 'rolling_hash'];
    factors.forEach(f => {
        document.getElementById(`val-${f}`).textContent = '0% Match';
        document.getElementById(`bar-${f}`).style.width = '0%';
    });
    
    UI.valFinal.textContent = '0%';
    UI.finalCircle.setAttribute('stroke-dasharray', '0, 100');
    
    const gradeBadge = document.getElementById('grade-badge');
    if (gradeBadge) {
        gradeBadge.className = 'grade-badge hidden';
    }
}

function showError(msg) {
    UI.errorMessage.textContent = msg;
    UI.errorToast.classList.remove('hidden');
}

function hideError() {
    UI.errorToast.classList.add('hidden');
}

// Support Tab key in textareas
function handleTab(e) {
    if (e.key === 'Tab') {
        e.preventDefault();
        const start = this.selectionStart;
        const end = this.selectionEnd;

        // Insert 4 spaces
        this.value = this.value.substring(0, start) + "    " + this.value.substring(end);
        this.selectionStart = this.selectionEnd = start + 4;
    }
}

UI.code1.addEventListener('keydown', handleTab);
UI.code2.addEventListener('keydown', handleTab);
