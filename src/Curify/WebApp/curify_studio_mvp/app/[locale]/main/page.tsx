"use client";

import { useEffect, useState } from "react";

import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { signOut } from "next-auth/react";

import Link from "next/link";

import { useModal } from "@/app/_hooks/useModal";
import CreateNewModal from "./CreateNewModal";
import Dropdown from "../_components/Dropdown";

export default function Main() {
  const router = useRouter();
  const t = useTranslations("main");

  const [projects, setProjects] = useState<Video.Info[]>([]);
  const [credits, setCredits] = useState<User.Info["credits"] | null>(null);

  const [videoData, setVideoData] = useState<Video.New | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<boolean>(false);

  const modal = useModal<undefined, Video.New>();

  // 打开弹窗的同时等待输入后的结果并赋值
  const openModal = async () => {
    const result = await modal.prompt();
    setVideoData(result);
    // 发出上传视频请求
    // .then 更新 projects
  };

  useEffect(() => {
    fetch("/data/userInfo.json")
      .then((res) => {
        if (!res.ok) throw new Error("Failed to fetch");
        return res.json();
      })
      .then((data: User.Info) => {
        setProjects(data.projects);
        setCredits(data.credits);
        setLoading(false);
      })
      .catch((err) => {
        console.error("Failed to load user info json file:", err);
        setError(true);
        setLoading(false);
      });
  }, []);

  useEffect(() => {
    if (videoData && videoData.videoFile) {
      const formData = new FormData();
      formData.append("videoFile", videoData.videoFile);
      console.log(videoData, formData.get("videoFile"));
    }
  }, [videoData]);

  return (
    <div className="flex min-h-screen relative">
      {/* Sidebar */}
      <div className="w-64 bg-gray-100 p-6 flex flex-col justify-between">
        <div>
          <div className="mb-8">
            <h1 className="text-2xl font-bold text-blue-600">Curify Studio</h1>
          </div>
          <nav className="space-y-4">
            <Link href="/main">
              <span className="block text-gray-800 hover:text-blue-600 cursor-pointer">
                🎬 {t("page_side_translation")}
              </span>
            </Link>
            <span className="block text-gray-400 cursor-not-allowed select-none">
              🪄 Video Generation (coming soon)
            </span>
          </nav>
        </div>

        <Dropdown
          able={!!credits}
          trigger={
            <Link href="/charge">
              <div className="text-sm text-gray-600 border-t pt-4 cursor-pointer hover:bg-gray-200 rounded px-2 py-2 transition">
                <p className="font-semibold">👤 Jane Doe</p>
                {credits ? (
                  <p>
                    Credits: {credits.paidCredits} (incl. {credits.freeCredits}{" "}
                    free)
                  </p>
                ) : (
                  <p>Loading credits...</p>
                )}
              </div>
            </Link>
          }
        >
          <div className="flex flex-col">
            <Link className="px-3 py-2 w-full" href="/contact">
              联系我们
            </Link>
            <a
              className="px-3 py-2 w-full cursor-pointer"
              onClick={() => {
                signOut({ redirect: false })
                  .then((result) => {
                    console.log("sign out:", result); // 查看结果
                    router.replace("/");
                  })
                  .catch((err) => {
                    console.error("Failed to sign out:", err);
                  });
              }}
            >
              退出登录
            </a>
          </div>
        </Dropdown>
      </div>

      {/* Main Content */}
      <div className="flex-1 p-6">
        <div className="flex justify-end items-center mb-6 gap-3">
          <Link href="/contact">
            <button className="bg-white border text-gray-800 px-4 py-2 rounded hover:bg-gray-100">
              Contact Sales
            </button>
          </Link>
          <Link href="/charge">
            <button className="bg-gray-200 text-gray-800 px-4 py-2 rounded hover:bg-gray-300">
              View Dashboard
            </button>
          </Link>
        </div>

        {/* Upload Button */}
        <div className="mb-6">
          <button
            onClick={openModal}
            className="w-full bg-blue-600 text-white px-4 py-3 rounded-lg hover:bg-blue-700 transition"
          >
            + Upload New Video
          </button>
        </div>

        <h2 className="text-xl font-bold mb-4">Your Projects</h2>
        {loading && <p className="text-gray-500">Loading projects...</p>}
        {error && (
          <p className="text-red-600">
            Failed to load projects. Please try again.
          </p>
        )}

        {!loading && !error && (
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4">
            {projects.map((project) => (
              <Link key={project.id} href={`/magic/${project.id}`}>
                <div className="border rounded-lg shadow hover:shadow-lg transition cursor-pointer bg-white">
                  {/* <video
                    src={project.thumbnail}
                    className="w-full h-40 object-cover rounded-t-lg"
                    muted
                  /> */}
                  <div className="p-3">
                    <p className="font-medium">{project.title}</p>
                    <p className="text-sm text-gray-500">
                      Status: {project.status}
                    </p>
                  </div>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>

      <CreateNewModal
        isOpen={modal.open}
        onClose={modal.close}
        onConfirm={(data) => modal.confirm(data)}
      />
    </div>
  );
}
