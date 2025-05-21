"use client";

import MainButton from "./MainButton";

export default function Main() {
  return (
    <div className="flex justify-center min-h-screen relative max-w-7xl mx-auto">
      <div className="flex items-center w-[calc(100%-2.5rem)] gap-12">
        <MainButton
          title={"Generate Lip-Synced Video"}
          subject={
            "Make Your Characters Truly Speak Anything with Accurate Lip Sync"
          }
          disabled
          onClick={() => {}}
        />
        <MainButton
          title={"Generate Translated Video"}
          subject={
            "Accurate Localization—Translate Your Videos into Any Language"
          }
          onClick={() => {}}
        />
      </div>
    </div>
  );
}
