import React, { useState } from "react";

export default function TranslationJobPage() {
  const [projectName, setProjectName] = useState("");
  const [videoFile, setVideoFile] = useState<File | null>(null);
  const [targetLang, setTargetLang] = useState("zh");

  const handleUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setVideoFile(e.target.files[0]);
    }
  };

  const handleTranslate = () => {
    if (!videoFile) {
      alert("Please upload a video file before translating.");
      return;
    }

    // Simulate processing or send request to backend
    console.log("Translating with settings:");
    console.log("Project Name:", projectName || "Untitled");
    console.log("Target Language:", targetLang);
    console.log("Video File:", videoFile.name);
    alert("Translation started! (simulation)");
  };

  return (
    <div className="max-w-2xl mx-auto p-6">
      <h2 className="text-2xl font-bold mb-4">Start a New Translation</h2>

      {/* Project Name (Optional) */}
      <label className="block mb-2 font-medium">Project Name (optional)</label>
      <input
        type="text"
        placeholder="e.g. Product Demo or leave blank"
        value={projectName}
        onChange={(e) => setProjectName(e.target.value)}
        className="w-full px-4 py-2 mb-4 border rounded"
      />

      {/* Video Upload */}
      <label className="block mb-2 font-medium">Upload Video</label>
      <input
        type="file"
        accept="video/*"
        onChange={handleUpload}
        className="mb-4"
      />
      {videoFile && <p className="text-sm text-gray-500 mb-2">Selected: {videoFile.name}</p>}

      {/* Language Dropdown */}
      <label className="block mb-2 font-medium">Target Language</label>
      <select
        value={targetLang}
        onChange={(e) => setTargetLang(e.target.value)}
        className="w-full px-4 py-2 mb-6 border rounded"
      >
        <option value="zh">Chinese (zh)</option>
        <option value="en">English (en)</option>
        <option value="jp">Japanese (jp)</option>
        <option value="kr">Korean (kr)</option>
      </select>

      {/* Translate Button */}
      <button
        onClick={handleTranslate}
        className="bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700 transition"
      >
        Translate
      </button>
    </div>
  );
}
