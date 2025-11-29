const form = document.getElementById("chatForm");
    const input = document.getElementById("userInput");
    const messages = document.getElementById("messages");

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const text = input.value.trim();
      if (!text) return;

      messages.innerHTML += `<div class="msg user">Tú: ${text}</div>`;
      input.value = "";
      const useAudio = document.getElementById('useAudio').checked;
      const body = `message=${encodeURIComponent(text)}&audio=${useAudio?1:0}`;
      const response = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body
      });

      const data = await response.json();
      messages.innerHTML += `<div class="msg bot">Bot: ${data.response}</div>`;
      // if audio present, play it
      if (data.audio_base64) {
        try {
          const audioSrc = 'data:audio/mpeg;base64,' + data.audio_base64;
          const audio = new Audio(audioSrc);
          // allow autoplay in some browsers by trying to play
          audio.play().catch(()=>{});
        } catch (err) {
          console.warn('Error reproduciendo audio:', err);
        }
      }
      messages.scrollTop = messages.scrollHeight;
    });

    // --- Microphone / SpeechRecognition support ---
    const micBtn = document.getElementById('micBtn');
    const recStatus = document.getElementById('recStatus');
    let recognition = null;
    let recognizing = false;

    function supportsSpeechRecognition() {
      return !!(window.SpeechRecognition || window.webkitSpeechRecognition);
    }

    if (supportsSpeechRecognition()) {
      const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognition = new SR();
      recognition.lang = 'es-ES';
      recognition.interimResults = true;
      recognition.maxAlternatives = 1;

      recognition.onstart = () => {
        recognizing = true;
        recStatus.textContent = 'Grabando...';
        micBtn.textContent = '⏺️';
      };

      recognition.onend = () => {
        recognizing = false;
        recStatus.textContent = '';
        micBtn.textContent = '🎤';
      };

      recognition.onerror = (e) => {
        console.warn('SpeechRecognition error', e);
        recStatus.textContent = 'Error de micrófono';
      };

      recognition.onresult = (event) => {
        let interim = '';
        let final = '';
        for (let i = event.resultIndex; i < event.results.length; ++i) {
          const res = event.results[i];
          if (res.isFinal) final += res[0].transcript;
          else interim += res[0].transcript;
        }
        // show interim in input, final submits
        if (interim) {
          input.value = interim;
        }
        if (final) {
          input.value = final;
          // auto-submit
          form.dispatchEvent(new Event('submit', {cancelable: true}));
        }
      };

      micBtn.addEventListener('click', () => {
        if (!recognition) return;
        if (recognizing) {
          recognition.stop();
        } else {
          try {
            recognition.start();
          } catch (err) {
            console.warn('recognition start error', err);
          }
        }
      });

    } else {
      // disable mic button if unsupported
      micBtn.disabled = true;
      micBtn.title = 'Tu navegador no soporta reconocimiento de voz';
    }



    // Upload functionality removed from UI per configuration
