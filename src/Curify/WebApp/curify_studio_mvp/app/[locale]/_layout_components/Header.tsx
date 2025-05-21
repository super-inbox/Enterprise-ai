"use client";

import Image from "next/image";
import BtnN from "../_components/button/ButtonNormal";
import Link from "next/link";
import { useAtom } from "jotai";
import { drawerAtom, headerAtom } from "@/app/atoms/atoms";

export default function Header() {
  const [drawerState, setDrawerState] = useAtom(drawerAtom);
  const [headerState, setHeaderState] = useAtom(headerAtom);

  return (
    <header className="flex px-8 py-3 fixed z-10 top-0 w-full bg-transparent">
      <div className="flex items-center justify-between px-8 py-3 w-full bg-white/80 rounded-2xl">
        {/* 左侧 */}
        <div className="relative w-40 aspect-[160/38.597]">
          <Link href={"/"}>
            <Image src="/logo.svg" alt="logo" fill className="object-contain" />
          </Link>

          {/* 操作导航区域 */}
          <div></div>
        </div>

        {/* 按钮区 */}
        <div>
          <BtnN
            whiteConfig={["no-bg", "no-border", "no-hover"]}
            onClick={() => setDrawerState("signin")}
          >
            Sign in
          </BtnN>
          <BtnN onClick={() => setDrawerState("signup")}>Sign Up for Free</BtnN>
          <BtnN
            whiteConfig={["no-bg", "no-border", "no-hover"]}
            onClick={() => setDrawerState("emailout")}
          >
            Customization
          </BtnN>
        </div>
      </div>
    </header>
  );
}
