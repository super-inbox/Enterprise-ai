import React, { useEffect, useState } from "react";
import Link from "next/link";

interface Project {
  id: string;
  title: string;
  thumbnail: string;
}

export default function TranslationProjectsPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<boolean>(false);

  useEffect(() => {
    fetch("/data/TranslationProjects.json")
      .then((res) => {
        if (!res.ok) throw new Error("Failed to fetch");
        return res.json();
      })
      .then((data) => {
        setProjects(data);
        setLoading(false);
      })
      .catch((err) => {
        console.error("Failed to load projects json file:", err);
        setError(true);
        setLoading(false);
      });
  }, []);

  return (
    <div className="p-6">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold">Your Projects</h2>
        <Link href="/TranslationJobPage">
          <button className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 transition">
            Upload New Video
          </button>
        </Link>
      </div>

      {loading && <p className="text-gray-500">Loading projects...</p>}
      {error && <p className="text-red-600">Failed to load projects. Please try again.</p>}

      {!loading && !error && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {projects.map((project) => (
            <Link key={project.id} href={`/translations/${project.id}`}>
              <div className="border rounded-lg shadow hover:shadow-lg transition cursor-pointer">
                <video
                  src={project.thumbnail}
                  className="w-full h-40 object-cover rounded-t-lg"
                  muted
                />
                <div className="p-3">
                  <p className="font-medium">{project.title}</p>
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
