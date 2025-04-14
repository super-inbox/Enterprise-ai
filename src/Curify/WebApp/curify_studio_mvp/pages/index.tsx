import React from "react";

export default function Home() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center">
      <h1 className="text-4xl font-bold mb-4">Welcome to Curify Studio</h1>
      <p className="text-lg mb-8">Localize your videos with AI-powered dubbing and subtitles</p>
      <div className="flex gap-4">
        <button
          disabled
          className="px-4 py-2 bg-blue-300 text-white rounded-lg cursor-not-allowed"
        >
          Book a Demo
        </button>
        <a href="/translationProjectsPage" className="px-4 py-2 bg-green-500 text-white rounded-lg">Try it Free</a>
        <a href="/loginPage" className="px-4 py-2 bg-gray-500 text-white rounded-lg">Login</a>
      </div>
    </div>
  );
}
