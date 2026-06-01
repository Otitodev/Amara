import { useState, useRef, useEffect } from "react";
import { uploadDocument, listVoices } from "../api";

const FALLBACK_PROVIDERS = {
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

export default function UploadForm({ onJobCreated, onUploadStart }) {
  const [providers, setProviders] = useState(FALLBACK_PROVIDERS);
  const [provider, setProvider] = useState("edge");
  const [voice, setVoice] = useState(FALLBACK_PROVIDERS.edge.voices[0]);
  const [scriptMode, setScriptMode] = useState("audiobook");
  const [uploading, setUploading] = useState(false);
  const [uploadingFile, setUploadingFile] = useState(null);
  const [error, setError] = useState(null);
  const [dragOver, setDragOver] = useState(false);
  const fileInputRef = useRef(null);

  useEffect(() => {
    listVoices()
      .then((data) => {
        if (data && Object.keys(data).length > 0) {
          const mapped = {};
          for (const [key, info] of Object.entries(data)) {
            mapped[key] = {
              label: `${key.charAt(0).toUpperCase() + key.slice(1)} TTS`,
              voices: info.voices || [],
            };
          }
          setProviders(mapped);
          if (mapped[provider]) {
            setVoice(mapped[provider].voices[0] || "");
          }
        }
      })
      .catch(() => {
        // Keep using fallback providers
      });
  }, []);

  const handleProviderChange = (e) => {
    const p = e.target.value;
    setProvider(p);
    const voices = providers[p]?.voices || [];
    setVoice(voices[0] || "");
  };

  const resetFileInput = () => {
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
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
    setUploadingFile(file.name);
    onUploadStart?.();
    try {
      const job = await uploadDocument(file, provider, voice, scriptMode);
      onJobCreated(job);
    } catch (err) {
      setError(err.response?.data?.detail || "Upload failed");
    } finally {
      setUploading(false);
      setUploadingFile(null);
      resetFileInput();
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
            {Object.entries(providers).map(([key, { label }]) => (
              <option key={key} value={key}>
                {label}
              </option>
            ))}
          </select>
        </label>

        <label>
          Voice
          <select value={voice} onChange={(e) => setVoice(e.target.value)}>
            {(providers[provider]?.voices || []).map((v) => (
              <option key={v} value={v}>
                {v}
              </option>
            ))}
          </select>
        </label>

        <label>
          Audiobook Mode
          <select value={scriptMode} onChange={(e) => setScriptMode(e.target.value)}>
            <option value="audiobook">Audiobook</option>
            <option value="faithful">Faithful</option>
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
        onClick={() => {
          resetFileInput();
          fileInputRef.current?.click();
        }}
      >
        <div className="drop-zone-icon">
          {uploading ? (
            <span className="spinner-icon" />
          ) : (
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
              <polyline points="17 8 12 3 7 8" />
              <line x1="12" y1="3" x2="12" y2="15" />
            </svg>
          )}
        </div>
        {uploading ? (
          <p>Processing <strong>{uploadingFile}</strong>…</p>
        ) : (
          <p>Drag & drop a file, or click to browse</p>
        )}
        <span className="drop-zone-hint">PDF, DOCX, TXT, MD — up to 20MB</span>
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.docx,.txt,.md"
          hidden
          onChange={(e) => {
            const [file] = e.target.files || [];
            handleUpload(file);
          }}
        />
      </div>

      {error && <p className="error">{error}</p>}
    </div>
  );
}
