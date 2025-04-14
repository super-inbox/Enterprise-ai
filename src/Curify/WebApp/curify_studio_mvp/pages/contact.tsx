import Head from "next/head";
import { useState } from "react";

export default function ContactSalesPage() {
  const [form, setForm] = useState({
    email: "",
    subject: "",
    message: ""
  });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSend = () => {
    // Mock send logic
    alert(`Email sent from ${form.email} with subject: ${form.subject}`);
    setForm({ email: "", subject: "", message: "" });
  };

  return (
    <>
      <Head>
        <title>Contact Sales | Curify Studio</title>
      </Head>
      <div className="min-h-screen p-6 bg-gray-50">
        {/* Back to projects link */}
        <div className="mb-4">
          <a href="/translationProjectsPage" className="text-blue-600 hover:underline flex items-center gap-1">
            ← Back to Projects
          </a>
        </div>

        <h1 className="text-2xl font-bold mb-6 text-center text-gray-800">Contact the Curify Team</h1>

        {/* 3 Column Contact Layout */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-6xl mx-auto">
          {/* A. Email Contact */}
          <div className="bg-white p-6 rounded shadow">
            <h2 className="text-lg font-semibold mb-4">📧 Send us an email</h2>
            <input
              name="email"
              type="email"
              value={form.email}
              onChange={handleChange}
              placeholder="Your email address"
              className="w-full border rounded px-3 py-2 mb-3"
            />
            <input
              name="subject"
              type="text"
              value={form.subject}
              onChange={handleChange}
              placeholder="Subject"
              className="w-full border rounded px-3 py-2 mb-3"
            />
            <textarea
              name="message"
              rows={4}
              value={form.message}
              onChange={handleChange}
              placeholder="Your message"
              className="w-full border rounded px-3 py-2 mb-3"
            />
            <button
              onClick={handleSend}
              className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700"
            >
              Send Email
            </button>
          </div>

          {/* B. Calendly CTA */}
          <div className="bg-white p-6 rounded shadow flex flex-col items-center justify-center text-center">
            <h2 className="text-lg font-semibold mb-4">📅 Schedule a 15-min Call</h2>
            <p className="text-gray-600 mb-4">
              Talk to our team for product questions, feedback, or partnerships.
            </p>
            <a
              href="https://calendly.com/qqwjq9916/15-minute-meeting"
              target="_blank"
              className="bg-blue-100 text-blue-700 px-4 py-2 rounded hover:bg-blue-200"
              rel="noopener noreferrer"
            >
              Book via Calendly
            </a>
          </div>

          {/* C. Discord CTA */}
          <div className="bg-white p-6 rounded shadow flex flex-col items-center justify-center text-center">
            <h2 className="text-lg font-semibold mb-4">💬 Join Our Discord</h2>
            <p className="text-gray-600 mb-4">
              Chat with the team, request features, or get help from the community.
            </p>
            <a
              href="https://discord.gg/rKqzbvZu"
              target="_blank"
              className="bg-indigo-600 text-white px-4 py-2 rounded hover:bg-indigo-700"
              rel="noopener noreferrer"
            >
              Join Discord
            </a>
          </div>
        </div>
      </div>
    </>
  );
}
