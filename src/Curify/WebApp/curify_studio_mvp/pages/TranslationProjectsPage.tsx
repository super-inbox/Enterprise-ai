import React, { useEffect, useState } from "react";
import Link from "next/link";
import TranslationJobModal from "../components/translationJobModal";

interface Project {
  id: string;
  title: string;
  thumbnail: string;
  status: string;
}

interface UserCredits {
  paidCredits: number;
  freeCredits: number;
  plan: string;
}

interface UserInfo {
  userCredits: UserCredits;
  projects: Project[];
}

export default function TranslationProjectsPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [credits, setCredits] = useState<UserCredits | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<boolean>(false);
  const [showModal, setShowModal] = useState<boolean>(false);

  useEffect(() => {
    fetch("/data/userInfo.json")
      .then((res) => {
        if (!res.ok) throw new Error("Failed to fetch");
        return res.json();
      })
      .then((data: UserInfo) => {
        setProjects(data.projects);
        setCredits(data.userCredits);
        setLoading(false);
      })
      .catch((err) => {
        console.error("Failed to load user info json file:", err);
        setError(true);
        setLoading(false);
      });
  }, []);

  return (
    <div className="flex min-h-screen relative">
      {/* Sidebar */}
      <div className="w-64 bg-gray-100 p-6 flex flex-col justify-between">
        <div>
          <div className="mb-8">
            <h1 className="text-2xl font-bold text-blue-600">Curify Studio</h1>
          </div>
          <nav className="space-y-4">
            <Link href="/translationProjectsPage">
              <span className="block text-gray-800 hover:text-blue-600 cursor-pointer">
                🎬 Video Translation
              </span>
            </Link>
            <span className="block text-gray-400 cursor-not-allowed select-none">
              🪄 Video Generation (coming soon)
            </span>
          </nav>
        </div>
        <Link href="/dashboard">
          <div className="text-sm text-gray-600 border-t pt-4 cursor-pointer hover:bg-gray-200 rounded px-2 py-2 transition">
            <p className="font-semibold">👤 Jane Doe</p>
            {credits ? (
              <p>Credits: {credits.paidCredits} (incl. {credits.freeCredits} free)</p>
            ) : (
              <p>Loading credits...</p>
            )}
          </div>
        </Link>
      </div>

      {/* Main Content */}
      <div className="flex-1 p-6">
        <div className="flex justify-end items-center mb-6 gap-3">
          <Link href="/contact">
            <button className="bg-white border text-gray-800 px-4 py-2 rounded hover:bg-gray-100">
              Contact Sales
            </button>
          </Link>
          <Link href="/dashboard">
            <button className="bg-gray-200 text-gray-800 px-4 py-2 rounded hover:bg-gray-300">
              View Dashboard
            </button>
          </Link>
        </div>

        {/* Upload Button */}
        <div className="mb-6">
          <button
            onClick={() => setShowModal(true)}
            className="w-full bg-blue-600 text-white px-4 py-3 rounded-lg hover:bg-blue-700 transition"
          >
            + Upload New Video
          </button>
        </div>

        <h2 className="text-xl font-bold mb-4">Your Projects</h2>
        {loading && <p className="text-gray-500">Loading projects...</p>}
        {error && <p className="text-red-600">Failed to load projects. Please try again.</p>}

        {!loading && !error && (
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4">
            {projects.map((project) => (
              <Link key={project.id} href={`/translations/${project.id}`}>
                <div className="border rounded-lg shadow hover:shadow-lg transition cursor-pointer bg-white">
                  <video
                    src={project.thumbnail}
                    className="w-full h-40 object-cover rounded-t-lg"
                    muted
                  />
                  <div className="p-3">
                    <p className="font-medium">{project.title}</p>
                    <p className="text-sm text-gray-500">Status: {project.status}</p>
                  </div>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>

      {showModal && <TranslationJobModal onClose={() => setShowModal(false)} />}
    </div>
  );
}
