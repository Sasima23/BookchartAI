const playTtsBtn = document.getElementById('playTtsBtn');
const audioPlayer = document.getElementById('audioPlayer');
const audioPlayerContainer = document.getElementById('audioPlayerContainer');
const loadingTts = document.getElementById('loadingTts');
const bookContent = document.getElementById('bookContent').value;

function getSelectedReadLanguage() {
    return document.querySelector('input[name="readLanguage"]:checked').value;
}

playTtsBtn.addEventListener('click', async function() {
    if (!bookContent || bookContent.trim() === '') {
        alert('No content available to read');
        return;
    }
    
    const language = getSelectedReadLanguage();
    
    playTtsBtn.disabled = true;
    loadingTts.classList.remove('d-none');
    audioPlayerContainer.classList.add('d-none');
    
    try {
        const response = await fetch('/api/tts', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ text: bookContent, language })
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const url = URL.createObjectURL(blob);
            audioPlayer.src = url;
            audioPlayerContainer.classList.remove('d-none');
            audioPlayer.play();
        } else {
            const result = await response.json();
            alert(result.error || 'Text-to-speech failed');
        }
    } catch (error) {
        alert('TTS error: ' + error.message);
    } finally {
        playTtsBtn.disabled = false;
        loadingTts.classList.add('d-none');
    }
});
