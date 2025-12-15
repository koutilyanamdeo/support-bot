const express = require('express');
const { spawn } = require('child_process');
const app = express();
const port = 3000;

app.use(express.json());

app.post('/api/ask', (req, res) => {
    const question = req.body.question;

    if (!question) {
        return res.status(400).json({ error: "Question is required" });
    }

    // IMPORTANT: On macOS, use 'python3' (or './venv/bin/python')
    const pythonProcess = spawn('python3', ['./python/query.py', question]);

    let dataBuffer = '';

    // Collect data from the Python script
    pythonProcess.stdout.on('data', (data) => {
        dataBuffer += data.toString();
    });

    // Handle errors
    pythonProcess.stderr.on('data', (data) => {
        console.error(`Python Error: ${data}`);
    });

    pythonProcess.on('close', (code) => {
        if (code !== 0) {
            return res.status(500).json({ error: "Failed to generate answer" });
        }
        res.json({ 
            question: question,
            answer: dataBuffer.trim() 
        });
    });
});

app.listen(port, () => {
    console.log(`Server running at http://localhost:${port}`);
});