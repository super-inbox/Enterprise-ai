import Link from "next/link";
import LanguageSwitcher from "./_layout_components/LanguageSwitcher";

export default async function Home() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center">
      <h1 className="text-4xl font-bold mb-4">Welcome to Curify Studio</h1>
      <p className="text-lg mb-8">
        Localize your videos with AI-powered dubbing and subtitles
      </p>
      <div className="flex gap-4">
        <Link href="/contact" className="px-4 py-2 bg-blue-500 text-white rounded-lg cursor-pointer">
          Book a Demo
        </Link>
        <Link href="/login" className="px-4 py-2 bg-green-500 text-white rounded-lg cursor-pointer">
          Try it Free
        </Link>
        <Link href="/login" className="px-4 py-2 bg-gray-500 text-white rounded-lg cursor-pointer">
          Login
        </Link>
        <LanguageSwitcher />
      </div>
    </div>
  );
}
