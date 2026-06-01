import axios from "axios";

const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000/api";

const api = axios.create({
  baseURL: API_BASE,
});

export async function uploadDocument(file, ttsProvider, ttsVoice, scriptMode) {
  const form = new FormData();
  form.append("file", file);
  if (ttsProvider) form.append("tts_provider", ttsProvider);
  if (ttsVoice) form.append("tts_voice", ttsVoice);
  if (scriptMode) form.append("script_mode", scriptMode);
  const { data } = await api.post("/upload", form);
  return data;
}

export async function getJob(jobId) {
  const { data } = await api.get(`/jobs/${jobId}`);
  return data;
}

export async function listJobs() {
  const { data } = await api.get("/jobs");
  return data;
}

export async function deleteJob(jobId) {
  await api.delete(`/jobs/${jobId}`);
}

export async function listVoices() {
  const { data } = await api.get("/voices");
  return data;
}

export function getAudioUrl(jobId) {
  return `${API_BASE.replace("/api", "")}/api/audio/${jobId}`;
}
