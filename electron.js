const { app, BrowserWindow } = require("electron");
const path = require("path");
const express = require("express");

// ---------- EXPRESS BACKEND ----------
const backend = express();
backend.use(express.json());

backend.post("/chat", (req, res) => {
    const userMsg = req.body.text || "";
    let reply = `BhaiBot: ${userMsg} ka jawab ye hai — chill reh bhai!`;
    
    // Safety check (simple)
    if (/nude|nudity|sex/i.test(userMsg)) {
        reply = "Maaf bhai — main aisi cheezen process nahi kar sakta.";
    }

    res.json({ reply });
});

backend.listen(3000, () => console.log("Backend running on http://localhost:3000"));

// ---------- ELECTRON WINDOW ----------
function createWindow() {
    const win = new BrowserWindow({
        width: 800,
        height: 600,
        webPreferences: {
            nodeIntegration: true,
            contextIsolation: false
        }
    });

    win.loadFile(path.join(__dirname, "frontend", "index.html"));
}

app.whenReady().then(createWindow);

app.on("window-all-closed", () => {
    if (process.platform !== "darwin") app.quit();
});