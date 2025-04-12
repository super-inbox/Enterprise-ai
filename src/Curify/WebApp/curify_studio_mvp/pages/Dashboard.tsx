import React from "react";
import Link from "next/link";

// Dashboard.jsx
export default function Dashboard() {
    return (
      <div className="p-6">
        <h2 className="text-xl font-bold mb-4">Welcome Back</h2>
        <div className="mb-4">Credits Remaining: 120 | Free Credits: 10 (exp. Mar 31)</div>
        <a className="btn" href="/upload">Upload New Video</a>
        <div className="mt-6">
          <h3 className="text-lg font-semibold mb-2">Your Projects</h3>
          {/* map user projects here */}
          <ul className="list-disc pl-6">
            <li><a href="/project/abc123">Product Intro Video (EN → FR)</a></li>
          </ul>
        </div>
      </div>
    );
  }