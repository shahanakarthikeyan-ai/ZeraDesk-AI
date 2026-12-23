
/* =========================================================
   ZERADESK AI
   Complete Chat Application JavaScript
   English + Tamil | Flask API | Voice Support
========================================================= */

"use strict";

/* -------------------- API CONFIGURATION -------------------- */

const API = {
    chat: "/api/chat",
    tickets: "/api/tickets",
    stats: "/api/stats",
    session: "/api/session"
};

/* -------------------- SESSION -------------------- */

let sessionId = localStorage.getItem("zera-session-id");

if (!sessionId) {
    sessionId =
        "zera-" +
        Date.now() +
        "-" +
        Math.random().toString(36).substring(2, 9);

    localStorage.setItem("zera-session-id", sessionId);
}

/* -------------------- GLOBAL VARIABLES -------------------- */

let voiceLang = "en-IN";
let voiceOutputEnabled = true;
let recording = false;
let recognizer = null;
let availableVoices = [];
let isSending = false;

/* -------------------- DOM ELEMENTS -------------------- */

const $ = (id) => document.getElementById(id);

const chatInput = $("chat-input");
const sendBtn = $("send-btn");
const messages = $("messages");
const micBtn = $("mic-btn");

const langToggle = $("lang-toggle");
const voiceToggle = $("voice-out-toggle");

const ticketList = $("ticket-list");
const statArr = $("stat-arr");
const statTickets = $("stat-tickets");

const voiceStatus = $("voice-status");
const suggestions = $("suggestions");

const sidebar = $("sidebar");
const mobileMenu = $("mobile-menu");
const sidebarToggle = $("sidebar-toggle");

/* -------------------- UTILITIES -------------------- */

function isTamil(text) {
    return /[\u0B80-\u0BFF]/.test(text || "");
}

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}

function updateStatus(message) {
    if (voiceStatus) {
        voiceStatus.textContent = message;
    }

    console.log("[ZeraDesk]", message);
}

function detectLanguage(text, serverLanguage) {
    const language = String(serverLanguage || "").toLowerCase();

    if (
        language.startsWith("ta") ||
        language.includes("tamil") ||
        isTamil(text)
    ) {
        return "ta-IN";
    }

    return "en-IN";
}

function normalizeSentiment(sentiment) {
    if (!sentiment) return "";

    if (typeof sentiment === "object") {
        return (
            sentiment.label ||
            sentiment.sentiment ||
            ""
        );
    }

    return String(sentiment);
}

/* -------------------- SESSION INITIALIZATION -------------------- */

async function initializeSession() {
    try {
        const response = await fetch(API.session);

        if (!response.ok) return;

        const data = await response.json();

        if (data.session_id) {
            sessionId = data.session_id;

            localStorage.setItem(
                "zera-session-id",
                sessionId
            );
        }

    } catch (error) {
        console.warn(
            "Using local session:",
            error.message
        );
    }
}

/* -------------------- CHAT DISPLAY -------------------- */

function removeWelcomeScreen() {
    const welcome = document.querySelector(".welcome-screen");

    if (welcome) {
        welcome.remove();
    }

    if (suggestions) {
        suggestions.style.display = "none";
    }
}

function scrollToBottom() {
    if (messages) {
        messages.scrollTop = messages.scrollHeight;
    }
}

function addMessage(text, sender = "agent", metadata = {}) {
    if (!messages) return;

    removeWelcomeScreen();

    const message = document.createElement("div");

    message.className = `msg ${sender}`;

    const avatar = sender === "user" ? "U" : "Z";

    const role = sender === "user"
        ? "You"
        : escapeHTML(metadata.agent || "ZeraDesk AI");

    const tags = [];

    if (metadata.intent) {
        tags.push(escapeHTML(metadata.intent));
    }

    const sentiment = normalizeSentiment(metadata.sentiment);

    if (sentiment) {
        tags.push(escapeHTML(sentiment));
    }

    message.innerHTML = `
        <div class="msg-avatar ${sender === "user" ? "user-avatar" : "sup"}">
            ${avatar}
        </div>

        <div class="msg-bubble">
            <div class="msg-meta">${role}</div>

            <p>${escapeHTML(text).replace(/\n/g, "<br>")}</p>

            ${
                tags.length
                    ? `<div class="msg-tags">${tags.join(" · ")}</div>`
                    : ""
            }
        </div>
    `;

    messages.appendChild(message);

    scrollToBottom();

    return message;
}

/* -------------------- TYPING INDICATOR -------------------- */

function showTyping() {
    if (!messages) return;

    removeTyping();

    const typing = document.createElement("div");

    typing.id = "zera-typing";
    typing.className = "msg agent typing-row";

    typing.innerHTML = `
        <div class="msg-avatar sup">Z</div>

        <div class="msg-bubble typing">
            <span></span>
            <span></span>
            <span></span>
        </div>
    `;

    messages.appendChild(typing);

    scrollToBottom();
}

function removeTyping() {
    const typing = $("zera-typing");

    if (typing) {
        typing.remove();
    }
}

/* -------------------- TEXT TO SPEECH -------------------- */

function loadVoices() {
    if (!("speechSynthesis" in window)) return;

    availableVoices = window.speechSynthesis.getVoices();
}

if ("speechSynthesis" in window) {
    loadVoices();

    window.speechSynthesis.onvoiceschanged = loadVoices;
}

function speak(text, language = "en-IN") {
    if (!voiceOutputEnabled || !text) return;

    if (!("speechSynthesis" in window)) {
        updateStatus("Speech output is not supported.");
        return;
    }

    const selectedLanguage = detectLanguage(text, language);

    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text);

    utterance.lang = selectedLanguage;
    utterance.rate = selectedLanguage === "ta-IN" ? 0.85 : 0.95;
    utterance.pitch = 1;
    utterance.volume = 1;

    loadVoices();

    let selectedVoice;

    if (selectedLanguage === "ta-IN") {
        selectedVoice = availableVoices.find(voice =>
            voice.lang.toLowerCase().startsWith("ta")
        );
    } else {
        selectedVoice =
            availableVoices.find(voice =>
                voice.lang.toLowerCase() === "en-in"
            ) ||
            availableVoices.find(voice =>
                voice.lang.toLowerCase().startsWith("en")
            );
    }

    if (selectedVoice) {
        utterance.voice = selectedVoice;
    }

    utterance.onstart = () => {
        updateStatus(
            selectedLanguage === "ta-IN"
                ? "தமிழில் பதில் பேசப்படுகிறது..."
                : "Speaking in English..."
        );
    };

    utterance.onend = () => {
        updateStatus("Voice output completed.");
    };

    utterance.onerror = (event) => {
        console.error("Speech error:", event);

        updateStatus("Audio playback failed.");
    };

    window.speechSynthesis.speak(utterance);
}

/* -------------------- VOICE OUTPUT TOGGLE -------------------- */

if (voiceToggle) {
    voiceToggle.addEventListener("click", () => {
        voiceOutputEnabled = !voiceOutputEnabled;

        if (!voiceOutputEnabled) {
            window.speechSynthesis?.cancel();

            voiceToggle.textContent = "🔇";
            voiceToggle.classList.remove("active");

            updateStatus("Voice output disabled.");

        } else {
            voiceToggle.textContent = "🔊";
            voiceToggle.classList.add("active");

            updateStatus("Voice output enabled.");
        }
    });
}

/* -------------------- LANGUAGE TOGGLE -------------------- */

if (langToggle) {
    langToggle.addEventListener("click", () => {
        voiceLang =
            voiceLang === "en-IN"
                ? "ta-IN"
                : "en-IN";

        langToggle.textContent =
            voiceLang === "ta-IN"
                ? "TA"
                : "EN";

        updateStatus(
            voiceLang === "ta-IN"
                ? "தமிழ் குரல் உள்ளீடு தேர்வு செய்யப்பட்டது."
                : "English voice input selected."
        );
    });
}

/* -------------------- SPEECH RECOGNITION -------------------- */

function initializeVoiceInput() {
    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        if (micBtn) {
            micBtn.disabled = true;
            micBtn.title = "Speech recognition is not supported.";
        }

        updateStatus("Use Chrome or Edge for voice input.");

        return;
    }

    recognizer = new SpeechRecognition();

    recognizer.continuous = false;
    recognizer.interimResults = true;
    recognizer.maxAlternatives = 1;

    recognizer.onstart = () => {
        recording = true;

        micBtn?.classList.add("recording");

        updateStatus(
            voiceLang === "ta-IN"
                ? "கேட்கிறது... தமிழில் பேசுங்கள்."
                : "Listening... Speak now."
        );
    };

    recognizer.onresult = (event) => {
        let finalTranscript = "";
        let interimTranscript = "";

        for (
            let i = event.resultIndex;
            i < event.results.length;
            i++
        ) {
            const transcript = event.results[i][0].transcript;

            if (event.results[i].isFinal) {
                finalTranscript += transcript;
            } else {
                interimTranscript += transcript;
            }
        }

        if (chatInput) {
            chatInput.value =
                finalTranscript || interimTranscript;
        }
    };

    recognizer.onerror = (event) => {
        console.error("Speech recognition error:", event.error);

        const errors = {
            "not-allowed": "Microphone permission denied.",
            "no-speech": "No speech detected. Please try again.",
            "network": "Speech recognition network error.",
            "audio-capture": "Microphone not found."
        };

        updateStatus(
            errors[event.error] || "Voice input error."
        );
    };

    recognizer.onend = () => {
        recording = false;

        micBtn?.classList.remove("recording");

        if (chatInput && chatInput.value.trim()) {
            updateStatus("Voice captured. Press Send to submit.");
        } else {
            updateStatus("Voice input stopped.");
        }
    };
}

if (micBtn) {
    micBtn.addEventListener("click", () => {
        if (!recognizer) {
            initializeVoiceInput();
        }

        if (!recognizer) return;

        if (recording) {
            recognizer.stop();
            return;
        }

        try {
            recognizer.lang = voiceLang;
            recognizer.start();

        } catch (error) {
            console.error(error);

            updateStatus("Could not start microphone. Try again.");
        }
    });
}

/* -------------------- SEND CHAT MESSAGE -------------------- */

async function sendMessage(message) {
    const userMessage = String(message || "").trim();

    if (!userMessage) {
        updateStatus("Please type a message first.");
        chatInput?.focus();
        return;
    }

    if (isSending) return;

    isSending = true;

    if (sendBtn) {
        sendBtn.disabled = true;
        sendBtn.textContent = "Sending...";
    }

    if (chatInput) {
        chatInput.value = "";
    }

    addMessage(userMessage, "user");

    showTyping();

    updateStatus("Connecting to ZeraDesk AI...");

    try {
        const response = await fetch(API.chat, {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: userMessage,
                session_id: sessionId
            })
        });

        if (!response.ok) {
            const errorText = await response.text();

            throw new Error(
                `Server error ${response.status}: ${errorText}`
            );
        }

        const data = await response.json();

        removeTyping();

        const reply =
            data.response ||
            data.reply ||
            data.answer ||
            "Sorry, I could not generate a response.";

        const responseLanguage = detectLanguage(
            reply,
            data.language
        );

        addMessage(reply, "agent", {
            agent: data.agent || "ZeraDesk AI",
            intent: data.intent,
            sentiment: data.sentiment
        });

        if (data.ticket_id) {
            addMessage(
                `Support ticket created: ${data.ticket_id}`,
                "agent"
            );
        }

        if (voiceOutputEnabled) {
            speak(reply, responseLanguage);
        }

        updateStatus("Response received successfully.");

        loadTickets();
        loadStats();

    } catch (error) {
        console.error("Chat API error:", error);

        removeTyping();

        addMessage(
            "Unable to connect to ZeraDesk AI. Please check the Flask server and try again.",
            "agent"
        );

        updateStatus("Server connection failed.");

    } finally {
        isSending = false;

        if (sendBtn) {
            sendBtn.disabled = false;
            sendBtn.innerHTML = 'Send <span>↗</span>';
        }

        chatInput?.focus();
    }
}

/* -------------------- SEND BUTTON CLICK -------------------- */

if (sendBtn) {
    sendBtn.addEventListener("click", () => {
        if (!chatInput) return;

        sendMessage(chatInput.value);
    });
}

/* -------------------- ENTER KEY SUPPORT -------------------- */

if (chatInput) {
    chatInput.addEventListener("keydown", (event) => {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();

            sendMessage(chatInput.value);
        }
    });
}

/* -------------------- QUICK SUGGESTIONS -------------------- */

if (suggestions) {
    suggestions.addEventListener("click", (event) => {
        const button = event.target.closest(
            "button, .suggestion-chip, .chip"
        );

        if (!button) return;

        const message =
            button.dataset.suggestion ||
            button.textContent.trim();

        if (message) {
            sendMessage(message);
        }
    });
}

/* -------------------- LOAD TICKETS -------------------- */

async function loadTickets() {
    if (!ticketList) return;

    try {
        const response = await fetch(API.tickets);

        if (!response.ok) {
            throw new Error("Ticket API unavailable");
        }

        const data = await response.json();

        const tickets = Array.isArray(data)
            ? data
            : data.tickets || [];

        if (!tickets.length) {
            ticketList.innerHTML =
                '<div class="empty-hint">No tickets yet</div>';

            return;
        }

        ticketList.innerHTML = tickets.slice(0, 8).map(ticket => {
            const id = escapeHTML(
                ticket.ticket_id || ticket.id || "Ticket"
            );

            const category = escapeHTML(
                ticket.category || "Support"
            );

            const status = escapeHTML(
                ticket.status || "Open"
            );

            return `
                <div class="ticket-item">
                    <div class="ticket-info">
                        <strong>${id}</strong>
                        <span>${category}</span>
                    </div>

                    <span class="ticket-status">${status}</span>
                </div>
            `;
        }).join("");

    } catch (error) {
        console.warn("Could not load tickets:", error.message);
    }
}

/* -------------------- LOAD SESSION STATS -------------------- */

async function loadStats() {
    try {
        const response = await fetch(API.stats);

        if (!response.ok) {
            throw new Error("Stats API unavailable");
        }

        const data = await response.json();

        if (statArr) {
            const autonomous =
                data.autonomous_rate ??
                data.autonomous_percentage ??
                data.autonomous ??
                data.arr ??
                "—";

            statArr.textContent =
                typeof autonomous === "number"
                    ? `${autonomous}%`
                    : autonomous;
        }

        if (statTickets) {
            statTickets.textContent =
                data.total_tickets ??
                data.tickets ??
                data.ticket_count ??
                "—";
        }

    } catch (error) {
        console.warn("Could not load stats:", error.message);
    }
}

/* -------------------- SIDEBAR CONTROLS -------------------- */

if (mobileMenu && sidebar) {
    mobileMenu.addEventListener("click", () => {
        sidebar.classList.toggle("open");
    });
}

if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener("click", () => {
        sidebar.classList.toggle("collapsed");
    });
}

/* -------------------- INITIALIZATION -------------------- */

document.addEventListener("DOMContentLoaded", async () => {
    console.log("ZeraDesk AI initialized.");

    updateStatus("Your AI assistant is ready to help.");

    await initializeSession();

    loadTickets();
    loadStats();

    if (chatInput) {
        chatInput.focus();
    }

    console.log("Chat button:", sendBtn);
    console.log("Chat input:", chatInput);
    console.log("Chat messages:", messages);

    if (!sendBtn || !chatInput || !messages) {
        console.error(
            "Required chat HTML elements are missing. Check index.html IDs."
        );
    }
});
