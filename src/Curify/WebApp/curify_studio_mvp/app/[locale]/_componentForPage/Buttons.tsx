"use client";

import BtnP from "../_components/button/ButtonPrimary";
import Icon from "../_components/Icon";
import { useAtom } from "jotai";
import { drawerAtom } from "@/app/atoms/drawer";

export default function Buttons() {
  const [open, setOpen] = useAtom(drawerAtom);

  return (
    <div className="flex">
      <BtnP onClick={() => setOpen("signin")}>Try Free</BtnP>
      <div className="w-9" />
      <BtnP type="google" onClick={() => {}}>
        <Icon name="google" sizeLevel={6} />
        <span className="ml-2.5">Sign in with Google</span>
      </BtnP>
    </div>
  );
}
