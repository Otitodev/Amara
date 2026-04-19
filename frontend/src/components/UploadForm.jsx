import { useState, useRef } from "react";
import { uploadDocument } from "../api";

const PROVIDERS = {
  edge: {
    label: "Edge TTS (Free)",
    voices: [
      "en-US-AriaNeural",
      "en-US-GuyNeural",
      "en-US-JennyNeural",
      "en-GB-SoniaNeural",
      "en-GB-RyanNeural",
    ],
  },
  gtts: {
    label: "Google TTS (Free)",
    voices: ["en", "en-au", "en-uk", "en-us", "en-in"],
  },
  openai: {
    label: "OpenAI TTS (Paid)",
    voices: ["alloy", "echo", "fable", "onyx", "nova", "shimmer"],
  },
  elevenlabs: {
    label: "ElevenLabs (Paid)",
    voices: ["Rachel", "Adam", "Bella", "Antoni", "Elli", "Josh", "Arnold", "Domi", "Micheal"],
  },
};

export default function UploadForm({ onJobCreated }) {
  const [provider, setProvider] = useState("edge");
  const [voice, setVoice] = useState(PROVIDERS.edge.voices[0]);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState(null);
  const [dragOver, setDragOver] = useState(false);
  const fileInputRef = useRef(null);

  const handleProviderChange = (e) => {
    const p = e.target.value;
    setProvider(p);
    setVoice(PROVIDERS[p].voices[0]);
  };

  const handleUpload = async (file) => {
    if (!file) return;
    const allowed = [".pdf", ".docx", ".txt", ".md"];
    const ext = file.name.substring(file.name.lastIndexOf(".")).toLowerCase();
    if (!allowed.includes(ext)) {
      setError(`Unsupported file type: ${ext}`);
      return;
    }
    setError(null);
    setUploading(true);
    try {
      const job = await uploadDocument(file, provider, voice);
      onJobCreated(job);
    } catch (err) {
      setError(err.response?.data?.detail || "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    handleUpload(file);
  };

  return (
    <div className="upload-form">
      <h2>Upload Document</h2>

      <div className="provider-select">
        <label>
          TTS Provider
          <select value={provider} onChange={handleProviderChange}>
            {Object.entries(PROVIDERS).map(([key, { label }]) => (
              <option key={key} value={key}>
                {label}
              </option>
            ))}
          </select>
        </label>

        <label>
          Voice
          <select value={voice} onChange={(e) => setVoice(e.target.value)}>
            {PROVIDERS[provider].voices.map((v) => (
              <option key={v} value={v}>
                {v}
              </option>
            ))}
          </select>
        </label>
      </div>

      <div
        className={`drop-zone ${dragOver ? "drag-over" : ""}`}
        onDragOver={(e) => {
          e.preventDefault();
          setDragOver(true);
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
      >
        {uploading ? (
          <p>Uploading...</p>
        ) : (
          <p>Drag & drop a file here, or click to browse</p>
        )}
        <span className="drop-zone-hint">PDF, DOCX, TXT, MD — up to 20MB</span>
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.docx,.txt,.md"
          hidden
          onChange={(e) => handleUpload(e.target.files[0])}
        />
      </div>

      {error && <p className="error">{error}</p>}
    </div>
  );
}
