// DOM elements
const messagesContainer = document.getElementById('messagesContainer');
const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const clearChatBtn = document.getElementById('clearChatBtn');
const voiceBtn = document.getElementById('voiceBtn');
const langIndicatorSpan = document.getElementById('langIndicator');
const messageCountSpan = document.getElementById('messageCount');
const ticketCountSpan = document.getElementById('ticketCount');
const ticketsListDiv = document.getElementById('ticketsList');

let messageCount = 0;
let recognition = null;
let isRecording = false;

// ---------- Voice Recognition Setup ----------
if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    // Set language to 'en-IN' (Indian English) – it still understands Tamil words reasonably well
    recognition.lang = 'en-IN';
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {
        isRecording = true;
        voiceBtn.classList.add('recording');
        voiceBtn.innerHTML = '<i class="fas fa-microphone-slash"></i>';
        addSystemMessage('🎤 Listening... Speak now.', 'info');
    };

    recognition.onend = () => {
        isRecording = false;
        voiceBtn.classList.remove('recording');
        voiceBtn.innerHTML = '<i class="fas fa-microphone"></i>';
    };

    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        messageInput.value = transcript;
        addSystemMessage(`🗣️ You said: "${transcript}"`, 'info');
        sendMessage(); // auto send
    };

    recognition.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        let errorMsg = '';
        switch(event.error) {
            case 'not-allowed':
                errorMsg = 'Microphone permission denied. Please allow microphone access and try again.';
                break;
            case 'no-speech':
                errorMsg = 'No speech detected. Please try again.';
                break;
            case 'audio-capture':
                errorMsg = 'No microphone found. Please check your microphone.';
                break;
            case 'network':
                errorMsg = 'Network error. Please check your connection.';
                break;
            default:
                errorMsg = `Voice error: ${event.error}. Please type your message.`;
        }
        addSystemMessage(`⚠️ ${errorMsg}`, 'error');
        isRecording = false;
        voiceBtn.classList.remove('recording');
        voiceBtn.innerHTML = '<i class="fas fa-microphone"></i>';
    };
} else {
    // Voice not supported
    voiceBtn.disabled = true;
    voiceBtn.style.opacity = '0.5';
    voiceBtn.title = 'Voice not supported in this browser. Please use Chrome, Edge, or Safari.';
    addSystemMessage('ℹ️ Voice input not supported in your browser. Please use Chrome, Edge, or Safari for voice features. You can still type your message.', 'info');
}

// Voice button click handler
if (voiceBtn && recognition) {
    voiceBtn.addEventListener('click', () => {
        if (isRecording) {
            recognition.stop();
        } else {
            try {
                recognition.start();
            } catch (e) {
                addSystemMessage('⚠️ Could not start voice. Please refresh and try again.', 'error');
            }
        }
    });
}

// Helper to add system messages (info, error, etc)
function addSystemMessage(text, type = 'info') {
    const msgDiv = document.createElement('div');
    msgDiv.className = 'message assistant-message';
    let colorStyle = '';
    if (type === 'error') colorStyle = 'color: #f87171; border-left: 3px solid #ef4444;';
    if (type === 'info') colorStyle = 'color: #94a3b8; font-style: italic;';
    msgDiv.innerHTML = `<div class="message-bubble" style="${colorStyle}"><i class="fas fa-info-circle"></i> ${escapeHtml(text)}</div>`;
    messagesContainer.appendChild(msgDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

// ---------- Rest of the chat logic (unchanged, but ensure system message works) ----------
function showWelcome() {
    messagesContainer.innerHTML = `
        <div class="message assistant-message">
            <div class="message-bubble">
                <div><i class="fas fa-headset"></i> <strong>Telecom AI Assistant</strong></div>
                <div style="margin-top: 8px;">Namaste! I'm your AI support agent. I can help with balance, recharge, network issues, and more. Speak or type in English or Tamil.</div>
                <div class="message-metadata" style="margin-top: 10px;">
                    <span>🌐 Bilingual</span>
                    <span>⚡ 24/7</span>
                    <span>🎤 Voice ready</span>
                </div>
            </div>
        </div>
        <div class="suggestions-row" style="display: flex; flex-wrap: wrap; gap: 10px; margin-top: 10px;">
            <button class="suggestion-chip">📱 Check balance</button>
            <button class="suggestion-chip">🌐 Internet not working</button>
            <button class="suggestion-chip">💳 Recharge plans</button>
            <button class="suggestion-chip">🎫 Bill complaint</button>
            <button class="suggestion-chip">🇮🇳 எனது இருப்பு</button>
            <button class="suggestion-chip">🇮🇳 இணையம் வேலை இல்லை</button>
        </div>
    `;
    attachSuggestionEvents();
}
showWelcome();

function attachSuggestionEvents() {
    document.querySelectorAll('.suggestion-chip').forEach(chip => {
        chip.removeEventListener('click', suggestionClickHandler);
        chip.addEventListener('click', suggestionClickHandler);
    });
}
function suggestionClickHandler(e) {
    messageInput.value = e.target.innerText;
    sendMessage();
}

async function sendMessage() {
    const message = messageInput.value.trim();
    if (!message) return;

    addMessageToUI(message, 'user');
    messageInput.value = '';
    messageInput.style.height = 'auto';

    showTypingIndicator();

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: message })
        });
        const data = await response.json();
        removeTypingIndicator();
        addMessageToUI(data.response, 'assistant', data);
        updateLanguageIndicator(data.language);
        loadTickets();
    } catch (err) {
        removeTypingIndicator();
        addSystemMessage('⚠️ Server error. Please try again.', 'error');
    }
}

function addMessageToUI(text, sender, metadata = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    let bubbleContent = `<div class="message-bubble"><div>${escapeHtml(text)}</div>`;
    if (metadata) {
        bubbleContent += `<div class="message-metadata">
            <span><i class="fas fa-globe"></i> ${metadata.language}</span>
            <span><i class="fas fa-face-smile"></i> ${metadata.sentiment}</span>
        </div>`;
        if (metadata.ticket_id) {
            bubbleContent += `<div class="ticket-badge"><i class="fas fa-ticket-alt"></i> Ticket: ${metadata.ticket_id}</div>`;
        }
    }
    bubbleContent += `</div>`;
    messageDiv.innerHTML = bubbleContent;
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;

    messageCount++;
    messageCountSpan.textContent = messageCount;
}

function showTypingIndicator() {
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message assistant-message';
    typingDiv.id = 'typingIndicator';
    typingDiv.innerHTML = `<div class="typing-indicator"><span></span><span></span><span></span></div>`;
    messagesContainer.appendChild(typingDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function removeTypingIndicator() {
    const el = document.getElementById('typingIndicator');
    if (el) el.remove();
}

function clearChat() {
    messagesContainer.innerHTML = '';
    showWelcome();
    messageCount = 0;
    messageCountSpan.textContent = '0';
}

function updateLanguageIndicator(lang) {
    if (lang === 'Tamil') {
        langIndicatorSpan.innerHTML = '<i class="fas fa-language"></i> Tamil';
    } else {
        langIndicatorSpan.innerHTML = '<i class="fas fa-language"></i> English';
    }
}

async function loadTickets() {
    try {
        const res = await fetch('/api/tickets');
        const tickets = await res.json();
        ticketCountSpan.textContent = tickets.length;
        if (tickets.length === 0) {
            ticketsListDiv.innerHTML = `<div class="empty-state"><i class="fas fa-inbox"></i><p>No tickets yet</p></div>`;
            return;
        }
        ticketsListDiv.innerHTML = tickets.map(t => `
            <div class="ticket-card">
                <div class="ticket-id">${escapeHtml(t.id)}</div>
                <div class="ticket-query">${escapeHtml(t.query.substring(0, 55))}${t.query.length > 55 ? '…' : ''}</div>
                <div class="ticket-meta">
                    <span class="ticket-sentiment sentiment-${t.sentiment.toLowerCase()}">${t.sentiment}</span>
                    <span class="ticket-type">${t.type}</span>
                </div>
            </div>
        `).join('');
    } catch(e) { console.error(e); }
}

function escapeHtml(str) {
    return str.replace(/[&<>]/g, function(m) {
        if (m === '&') return '&amp;';
        if (m === '<') return '&lt;';
        if (m === '>') return '&gt;';
        return m;
    });
}

// Auto resize textarea
messageInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = Math.min(this.scrollHeight, 100) + 'px';
});
messageInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});
sendBtn.addEventListener('click', sendMessage);
clearChatBtn.addEventListener('click', clearChat);

// periodic ticket refresh
setInterval(loadTickets, 4000);
loadTickets();