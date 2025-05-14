"use client";

import { useState, useEffect, useRef } from "react";
import { useTranslations } from "next-intl";

import Modal from "../_components/Modal";

interface Props {
  isOpen: boolean;
  onClose: () => void;
  onConfirm: (data: Video.New) => void;
}

export default function CreateNewModal(props: Props) {
  const t = useTranslations();

  const { isOpen, onClose, onConfirm } = props;

  const [projectName, setProjectName] = useState("");
  const [videoFile, setVideoFile] = useState<File | null>(null);
  const [targetLang, setTargetLang] = useState("zh");

  const fileRef = useRef<HTMLInputElement>(null);

  const handleUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setVideoFile(file);
    }
  };

  useEffect(() => {
    if (isOpen) {
      setProjectName("");
      setVideoFile(null);
      setTargetLang("zh");
    }
  }, [isOpen]);

  return (
    <Modal isOpen={isOpen} onClose={onClose}>
      <h2 className="text-xl font-bold mb-4">Start a New Translation</h2>

      <label className="block mb-2 font-medium">Project Name (optional)</label>
      <input
        type="text"
        value={projectName}
        onChange={(e) => setProjectName(e.target.value)}
        placeholder="e.g. Product Demo"
        className="w-full border px-3 py-2 rounded"
      />

      <div className="flex items-center py-4">
        <button
          onClick={() => fileRef.current?.click()}
          className="bg-blue-600 text-white px-4 py-2 rounded"
        >
          选择文件
        </button>
        <input
          ref={fileRef}
          type="file"
          onChange={handleUpload}
          className="hidden"
        />
        <p className="text-gray-600 px-4">{videoFile?.name || "尚未选择文件"}</p>
      </div>

      <label className="block mb-2 font-medium">Target Language</label>
      <select
        value={targetLang}
        onChange={(e) => setTargetLang(e.target.value)}
        className="w-full border px-3 py-2 rounded mb-6"
      >
        <option value="zh">Chinese (zh)</option>
        <option value="en">English (en)</option>
        <option value="jp">Japanese (jp)</option>
        <option value="kr">Korean (kr)</option>
      </select>

      <div className="flex justify-end gap-2">
        <button
          onClick={onClose}
          className="px-4 py-2 rounded border border-gray-300 text-gray-700 hover:bg-gray-100"
        >
          Cancel
        </button>
        <button
          onClick={() => onConfirm({ projectName, videoFile, targetLang })}
          className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 transition"
        >
          {t("confirm")}
        </button>
      </div>
    </Modal>
  );
}
