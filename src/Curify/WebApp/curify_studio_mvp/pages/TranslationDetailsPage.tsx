import React from "react";
import Link from "next/link";

export default function TranslationDetailsPage() {
  const mockPastProjects = [
    {
      title: "Product Intro (EN → FR)",
      thumbnail: "/preview1.mp4",
      route: "/TranslationDetailsPage",
    },
    {
      title: "Tutorial (EN → ZH)",
      thumbnail: "/preview2.mp4",
      route: "/TranslationDetailsPage",
    },
    {
      title: "Demo Pitch (EN → ES)",
      thumbnail: "/preview3.mp4",
      route: "/TranslationDetailsPage",
    },
  ];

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

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {mockPastProjects.map((project, idx) => (
          <Link key={idx} href={project.route}>
            <div className="border rounded-lg shadow hover:shadow-lg transition cursor-pointer">
              <video src={project.thumbnail} className="w-full h-40 object-cover rounded-t-lg" muted />
              <div className="p-3">
                <p className="font-medium">{project.title}</p>
              </div>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}
