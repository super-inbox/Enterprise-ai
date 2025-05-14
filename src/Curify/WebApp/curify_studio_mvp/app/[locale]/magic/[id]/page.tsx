"use client";

import { useEffect, useState } from "react";

interface Segment {
  start: string;
  end: string;
  original: string;
  translated: string;
}

interface TranslationData {
  segments: Segment[];
  originalVideo: string;
  translatedVideo: string;
}

export default function Magic({ params }: { params: { id: string } }) {
  const { id } = params;

  const [data, setData] = useState<TranslationData | null>(null);
  const [error, setError] = useState(false);
  const [activeTab, setActiveTab] = useState<"original" | "translated">(
    "original"
  );

  useEffect(() => {
    console.log(id);
    if (!id) return;

    fetch(`/data/translations/${id}.json`)
      .then((res) => {
        if (!res.ok) throw new Error(`Fetch failed`);
        return res.json();
      })
      .then(setData)
      .catch((err) => {
        console.error("Failed to load translation data:", err);
        setError(true);
      });
  }, [id]);

  if (error) {
    return (
      <div className="p-6 text-red-600">
        Failed to load translation details.
      </div>
    );
  }

  if (!data) {
    return (
      <div className="p-6 text-gray-500">Loading translation details...</div>
    );
  }

  const handleSegmentChange = (
    index: number,
    field: "original" | "translated",
    value: string
  ) => {
    setData((prev) => {
      if (!prev) return prev;
      const updatedSegments = [...prev.segments];
      updatedSegments[index] = { ...updatedSegments[index], [field]: value };
      return { ...prev, segments: updatedSegments };
    });
  };

  return (
    <div className="flex flex-col md:flex-row h-screen">
      {/* Left Panel: Editable Text Segments */}
      <div className="w-full md:w-1/2 p-4 overflow-y-auto">
        <h2 className="text-xl font-bold mb-4">Segment Translation</h2>
        <div className="space-y-4">
          {data.segments.map((segment, index) => (
            <div key={index} className="border rounded p-4 bg-white shadow-md">
              <p className="text-sm text-gray-500 mb-2">
                {segment.start} - {segment.end}
              </p>
              <div className="flex gap-4">
                <div className="w-1/2">
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Original
                  </label>
                  <textarea
                    className="w-full border rounded p-2 text-sm"
                    rows={2}
                    value={segment.original}
                    onChange={(e) =>
                      handleSegmentChange(index, "original", e.target.value)
                    }
                  />
                </div>
                <div className="w-1/2">
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Translated
                  </label>
                  <textarea
                    className="w-full border rounded p-2 text-sm"
                    rows={2}
                    value={segment.translated}
                    onChange={(e) =>
                      handleSegmentChange(index, "translated", e.target.value)
                    }
                  />
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Right Panel: Video Tabs */}
      <div className="w-full md:w-1/2 p-4">
        <h2 className="text-xl font-bold mb-4">Video Overview</h2>

        {/* Tabs */}
        <div className="flex gap-4 mb-4">
          <button
            onClick={() => setActiveTab("original")}
            className={`px-4 py-2 rounded ${
              activeTab === "original"
                ? "bg-blue-600 text-white"
                : "bg-gray-200 text-gray-800"
            }`}
          >
            Original Video
          </button>
          <button
            onClick={() => setActiveTab("translated")}
            className={`px-4 py-2 rounded ${
              activeTab === "translated"
                ? "bg-blue-600 text-white"
                : "bg-gray-200 text-gray-800"
            }`}
          >
            Translated Video
          </button>
        </div>

        {/* Video Panel */}
        <div className="w-full flex justify-center">
          <video
            src={
              activeTab === "original"
                ? data.originalVideo
                : data.translatedVideo
            }
            controls
            className="rounded shadow-md w-[640px] h-[360px] object-contain"
          />
        </div>

        {/* Download Button */}
        <div className="flex justify-center mt-6">
          <a
            href={data.translatedVideo}
            download
            className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 transition"
          >
            Download Translated Video
          </a>
        </div>
      </div>
    </div>
  );
}
