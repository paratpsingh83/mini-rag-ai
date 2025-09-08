const express = require("express");
const path = require("path");
const fetch = require("node-fetch");
require("dotenv").config();

const app = express();
const PORT = process.env.PORT || 3000;
const API_KEY = process.env.API_KEY || "my-secret-key";

app.use(express.json());
app.use(express.static(path.join(__dirname, "public")));

// Proxy: Ask
app.post("/ask", async (req, res) => {
  try {
    const response = await fetch("http://127.0.0.1:8000/ask", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-API-KEY": API_KEY,
      },
      body: JSON.stringify(req.body),
    });
    const data = await response.json();
    res.status(response.status).json(data);
  } catch (err) {
    res.status(500).json({ error: "Backend unreachable" });
  }
});

// Proxy: Ingest
app.post("/ingest", async (req, res) => {
  try {
    const response = await fetch("http://127.0.0.1:8000/ingest", {
      method: "POST",
      headers: { "X-API-KEY": API_KEY },
    });
    const data = await response.json();
    res.status(response.status).json(data);
  } catch (err) {
    res.status(500).json({ error: "Backend unreachable" });
  }
});

// Health
app.get("/health", async (req, res) => {
  try {
    const response = await fetch("http://127.0.0.1:8000/health");
    const data = await response.json();
    res.json(data);
  } catch {
    res.status(500).json({ error: "Backend not reachable" });
  }
});

// Fallback
app.get("*", (req, res) => {
  res.sendFile(path.join(__dirname, "public", "index.html"));
});

app.listen(PORT, () => {
  console.log(`✅ Frontend running at http://localhost:${PORT}`);
});
