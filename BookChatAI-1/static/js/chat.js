const chatMessages = document.getElementById('chatMessages');
const chatForm = document.getElementById('chatForm');
const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const bookId = document.getElementById('bookId').value;

function getSelectedLanguage() {
    return document.querySelector('input[name="language"]:checked').value;
}

function addMessage(content, isUser) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user-message' : 'ai-message'}`;
    
    if (!isUser) {
        const header = document.createElement('div');
        header.className = 'message-header';
        header.textContent = 'AI Assistant';
        messageDiv.appendChild(header);
    }
    
    const contentDiv = document.createElement('div');
    contentDiv.textContent = content;
    messageDiv.appendChild(contentDiv);
    
    if (!isUser) {
        const ttsBtn = document.createElement('button');
        ttsBtn.className = 'btn btn-sm btn-outline-success tts-btn';
        ttsBtn.innerHTML = '<i class="bi bi-volume-up"></i> Listen';
        ttsBtn.onclick = () => playTTS(content);
        messageDiv.appendChild(ttsBtn);
    }
    
    if (chatMessages.children[0]?.classList.contains('text-center')) {
        chatMessages.innerHTML = '';
    }
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

async function playTTS(text) {
    const language = getSelectedLanguage();
    
    try {
        const response = await fetch('/api/tts', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ text, language })
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const url = URL.createObjectURL(blob);
            const audio = new Audio(url);
            audio.play();
        } else {
            alert('Text-to-speech failed');
        }
    } catch (error) {
        alert('TTS error: ' + error.message);
    }
}

chatForm.addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const message = messageInput.value.trim();
    if (!message) return;
    
    const language = getSelectedLanguage();
    
    addMessage(message, true);
    messageInput.value = '';
    sendBtn.disabled = true;
    sendBtn.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Sending...';
    
    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ book_id: bookId, message, language })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            addMessage(result.response, false);
        } else {
            alert(result.error || 'Chat failed');
        }
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        sendBtn.disabled = false;
        sendBtn.innerHTML = '<i class="bi bi-send"></i> Send';
    }
});
