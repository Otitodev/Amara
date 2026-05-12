import { useState } from "react";
import UploadForm from "./components/UploadForm";
import JobStatus from "./components/JobStatus";
import ConversionHistory from "./components/ConversionHistory";
import "./App.css";

function App() {
  const [activeJobId, setActiveJobId] = useState(null);
  const [historyKey, setHistoryKey] = useState(0);

  const handleJobCreated = (job) => {
    setActiveJobId(job.job_id);
  };

  const handleUploadStart = () => {
    setActiveJobId(null);
  };

  const handleDone = () => {
    setHistoryKey((k) => k + 1);
  };

  return (
    <div className="app">
      <header>
        <h1>Amara</h1>
        <p className="subtitle">Document to Audiobook</p>
      </header>

      <main>
        <UploadForm onJobCreated={handleJobCreated} onUploadStart={handleUploadStart} />
        {activeJobId && (
          <JobStatus jobId={activeJobId} onDone={handleDone} />
        )}
        <ConversionHistory refreshKey={historyKey} />
      </main>
    </div>
  );
}

export default App;
