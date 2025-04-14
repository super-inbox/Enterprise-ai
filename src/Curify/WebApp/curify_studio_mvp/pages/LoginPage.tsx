// pages/login.tsx
import { FcGoogle } from "react-icons/fc";
import Head from "next/head";
import { signIn } from "next-auth/react";

export default function LoginPage() {
  return (
    <>
      <Head>
        <title>Login | Curify Studio</title>
      </Head>
      <div className="flex min-h-screen bg-gray-50">
        {/* Left Panel */}
        <div className="w-full md:w-1/2 flex flex-col justify-center px-10">
          <h1 className="text-3xl font-bold mb-2 text-gray-800">Welcome to Curify Studio</h1>
          <p className="text-sm text-gray-600 mb-6">
            Join creators using AI to localize videos in minutes.
          </p>

          <button
            onClick={() => signIn("google")}
            className="flex items-center justify-center gap-2 border rounded-lg px-4 py-2 mb-4 hover:bg-gray-100 transition"
          >
            <FcGoogle className="text-xl" />
            <span>Sign up with Google</span>
          </button>

          <div className="flex items-center gap-2 text-sm text-gray-400 mb-6">
            <span className="flex-1 h-px bg-gray-300" />
            Or sign up with email
            <span className="flex-1 h-px bg-gray-300" />
          </div>

          <form className="flex flex-col gap-4">
            <input
              type="email"
              placeholder="Enter your email"
              className="border px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <input
              type="password"
              placeholder="Password"
              className="border px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <button
              type="submit"
              className="bg-blue-600 text-white rounded-lg py-2 hover:bg-blue-700 transition"
            >
              Sign up
            </button>
          </form>

          <p className="text-sm text-gray-600 mt-4">
            Already have an account?{" "}
            <a href="#" className="text-blue-600 hover:underline">
              Sign in
            </a>
          </p>
        </div>

        {/* Right Panel */}
        <div className="hidden md:flex w-1/2 bg-gray-100 items-center justify-center p-10">
          <div className="text-center">
            <h2 className="text-2xl font-semibold mb-4">Intelligent video translation at scale</h2>
            <img
              src="/sample-dashboard.png"
              alt="Dashboard Preview"
              className="rounded-lg shadow-lg border"
            />
          </div>
        </div>
      </div>
    </>
  );
}
