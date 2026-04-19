import { useState, useEffect } from "react";
import { getJob } from "../api";
import AudioPlayer from "./AudioPlayer";

const STATUS_LABELS = {
  queued: "Queued",
  extracting: "Extracting text...",
  generating: "Generating audio...",
  done: "Done",
  failed: "Failed",
};

export default function JobStatus({ jobId, onDone }) {
  const [job, setJob] = useState(null);

  useEffect(() => {
    if (!jobId) return;

    let timer;
    const poll = async () => {
      try {
        const data = await getJob(jobId);
        setJob(data);
        if (data.status === "done" || data.status === "failed") {
          if (data.status === "done") onDone?.();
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
    { queued: 10, extracting: 30, generating: 60, done: 100, failed: 100 }[
      job.status
    ] || 0;

  return (
    <div className="job-status">
      <h3>{job.filename}</h3>
      <div className="progress-bar">
        <div
          className={`progress-fill ${job.status}`}
          style={{ width: `${progress}%` }}
        />
      </div>
      <p className="status-label">{STATUS_LABELS[job.status]}</p>
      {job.status === "failed" && (
        <p className="error">{job.error_message}</p>
      )}
      {job.status === "done" && <AudioPlayer jobId={job.job_id} />}
    </div>
  );
}
