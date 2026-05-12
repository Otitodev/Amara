import { useState, useEffect } from "react";
import { listJobs, deleteJob } from "../api";
import AudioPlayer from "./AudioPlayer";

export default function ConversionHistory({ refreshKey }) {
  const [jobs, setJobs] = useState([]);

  const fetchJobs = async () => {
    try {
      const data = await listJobs();
      setJobs(data);
    } catch {
      /* ignore */
    }
  };

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- data fetch on mount/refresh
    fetchJobs();
  }, [refreshKey]);

  const handleDelete = async (jobId) => {
    try {
      await deleteJob(jobId);
      setJobs((prev) => prev.filter((j) => j.job_id !== jobId));
    } catch {
      /* ignore */
    }
  };

  if (jobs.length === 0) return null;

  return (
    <div className="history">
      <h2>Conversion History</h2>
      <div className="history-list">
        {jobs.map((job) => (
          <div key={job.job_id} className="history-item">
            <div className="history-info">
              <strong>{job.filename}</strong>
              <span className={`badge ${job.status}`}>{job.status}</span>
              <span className="meta">
                {job.tts_provider}
                {job.tts_voice ? ` / ${job.tts_voice}` : ""}
              </span>
              <span className="meta">mode: {job.script_mode}</span>
              {job.formatting_status && job.formatting_status !== "formatted" && (
                <span className="meta">formatting: {job.formatting_status}</span>
              )}
              <span className="meta">
                {new Date(job.created_at).toLocaleString()}
              </span>
              {job.audio_duration_seconds && (
                <span className="meta">{job.audio_duration_seconds}s</span>
              )}
            </div>
            <div className="history-actions">
              {job.status === "done" && <AudioPlayer jobId={job.job_id} />}
              <button
                className="delete-btn"
                onClick={() => handleDelete(job.job_id)}
              >
                Delete
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
