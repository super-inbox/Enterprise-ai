import React, { useState } from "react";

export default function TranslationJobModal({ onClose }: { onClose: () => void }) {
  const [projectName, setProjectName] = useState("");
  const [videoFile, setVideoFile] = useState<File | null>(null);
  const [targetLang, setTargetLang] = useState("zh");

  const handleUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setVideoFile(e.target.files[0]);
    }
  };

  const handleSubmit = () => {
    if (!videoFile) {
      alert("Please upload a video file.");
      return;
    }

    console.log("Submitting job:", { projectName, targetLang, videoFile });

    setTimeout(() => {
      onClose(); // Close modal after simulated submit
    }, 500);
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex justify-center items-center z-50">
      <div className="bg-white rounded-lg p-6 w-full max-w-lg shadow-lg relative">
        <h2 className="text-xl font-bold mb-4">Start a New Translation</h2>

        <label className="block mb-2 font-medium">Project Name (optional)</label>
        <input
          type="text"
          value={projectName}
          onChange={(e) => setProjectName(e.target.value)}
          placeholder="e.g. Product Demo"
          className="w-full border px-3 py-2 rounded mb-4"
        />

        <label className="block mb-2 font-medium">Upload Video</label>
        <input
          type="file"
          accept="video/*"
          onChange={handleUpload}
          className="mb-2"
        />
        {videoFile && (
          <p className="text-sm text-gray-600 mb-3">Selected: {videoFile.name}</p>
        )}

        <label className="block mb-2 font-medium">Target Language</label>
        <select
          value={targetLang}
          onChange={(e) => setTargetLang(e.target.value)}
          className="w-full border px-3 py-2 rounded mb-6"
        >
          <option value="zh">Chinese (zh)</option>
          <option value="en">English (en)</option>
          <option value="jp">Japanese (jp)</option>
          <option value="kr">Korean (kr)</option>
        </select>

        <div className="flex justify-end gap-2">
          <button
            onClick={onClose}
            className="px-4 py-2 rounded border border-gray-300 text-gray-700 hover:bg-gray-100"
          >
            Cancel
          </button>
          <button
            onClick={handleSubmit}
            className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 transition"
          >
            Submit
          </button>
        </div>
      </div>
    </div>
  );
}
