import { useState, useEffect, useRef } from "react";
import { getJob } from "../api";
import AudioPlayer from "./AudioPlayer";

const STATUS_LABELS = {
  queued: "Queued",
  extracting: "Extracting text...",
  formatting: "Formatting script...",
  generating: "Generating audio...",
  done: "Done",
  failed: "Failed",
};

export default function JobStatus({ jobId, onDone }) {
  const [job, setJob] = useState(null);
  const onDoneRef = useRef(onDone);

  useEffect(() => {
    onDoneRef.current = onDone;
  }, [onDone]);

  useEffect(() => {
    if (!jobId) return;

    let timer;
    const poll = async () => {
      try {
        const data = await getJob(jobId);
        setJob(data);
        if (data.status === "done" || data.status === "failed") {
          if (data.status === "done") onDoneRef.current?.();
          return;
        }
        timer = setTimeout(poll, 5000);
      } catch {
        timer = setTimeout(poll, 5000);
      }
    };

    poll();
    return () => clearTimeout(timer);
  }, [jobId]);

  if (!job) return null;

  const isTerminal = job.status === "done" || job.status === "failed";
  const progress =
    { queued: 10, extracting: 30, formatting: 55, generating: 75, done: 100, failed: 100 }[
      job.status
    ] || 0;

  return (
    <div className="job-status">
      <h3>{job.filename}</h3>
      <p className="meta">Mode: {job.script_mode}</p>
      <div className="progress-bar">
        <div
          className={`progress-fill ${job.status}`}
          style={{ width: `${progress}%` }}
        />
      </div>
      <p className="status-label">
        <span className={`status-dot ${job.status}`} />
        {STATUS_LABELS[job.status]}
      </p>
      {job.formatting_status && job.formatting_status !== "formatted" && isTerminal && (
        <p className="meta">Formatting: {job.formatting_status}</p>
      )}
      {job.formatting_error_message && job.status === "done" && (
        <p className="meta">Formatting fallback used: {job.formatting_error_message}</p>
      )}
      {job.status === "failed" && (
        <p className="error">{job.error_message}</p>
      )}
      {job.status === "done" && <AudioPlayer jobId={job.job_id} />}
    </div>
  );
}
