import { useState, useEffect } from "react";
import { listJobs, deleteJob } from "../api";
import AudioPlayer from "./AudioPlayer";

function formatDuration(seconds) {
  if (!seconds) return null;
  const m = Math.floor(seconds / 60);
  const s = seconds % 60;
  return m > 0 ? `${m}m ${s}s` : `${s}s`;
}

function formatDate(iso) {
  return new Date(iso).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  });
}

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
      <h2>History</h2>
      <div className="history-list">
        {jobs.map((job) => (
          <div key={job.job_id} className="history-item">
            <div className="history-header">
              <span className="history-filename">{job.filename}</span>
              <span className={`badge ${job.status}`}>{job.status}</span>
            </div>
            <div className="history-meta">
              <span>{job.tts_provider}{job.tts_voice ? ` · ${job.tts_voice}` : ""}</span>
              <span>{job.script_mode} mode</span>
              {formatDuration(job.audio_duration_seconds) && (
                <span>{formatDuration(job.audio_duration_seconds)}</span>
              )}
              <span>{formatDate(job.created_at)}</span>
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
