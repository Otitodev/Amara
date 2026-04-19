import { getAudioUrl } from "../api";

export default function AudioPlayer({ jobId }) {
  const url = getAudioUrl(jobId);

  return (
    <div className="audio-player">
      <audio controls src={url} />
      <a href={url} download className="download-btn">
        Download MP3
      </a>
    </div>
  );
}
