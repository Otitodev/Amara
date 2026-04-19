import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:8000/api",
});

export async function uploadDocument(file, ttsProvider, ttsVoice) {
  const form = new FormData();
  form.append("file", file);
  if (ttsProvider) form.append("tts_provider", ttsProvider);
  if (ttsVoice) form.append("tts_voice", ttsVoice);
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

export function getAudioUrl(jobId) {
  return `http://localhost:8000/api/audio/${jobId}`;
}
