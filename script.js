async function sendMessage() {
    const msgInput = document.getElementById("msg");
    const chatBox = document.getElementById("chatbox");
    let msg = msgInput.value.trim();
    if (!msg) return;

    // User message show karo
    chatBox.innerHTML += `<div class="message user">${msg}</div>`;
    chatBox.scrollTop = chatBox.scrollHeight;
    msgInput.value = "";

    try {
        let res = await fetch("http://127.0.0.1:8000/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text: msg })
        });

        let data = await res.json();
        chatBox.innerHTML += `<div class="message bot">${data.reply}</div>`;
        chatBox.scrollTop = chatBox.scrollHeight;

    } catch (err) {
        chatBox.innerHTML += `<div class="message bot">Error: Could not reach backend</div>`;
        chatBox.scrollTop = chatBox.scrollHeight;
        console.error(err);
    }
}