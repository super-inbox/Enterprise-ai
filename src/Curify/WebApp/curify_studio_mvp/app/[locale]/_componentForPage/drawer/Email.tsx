"use client";

import { useAtom } from "jotai";
import { drawerAtom } from "@/app/atoms/drawer";
import Drawer from "../../_layout_components/Drawer";

export default function Email() {
  const [state, setState] = useAtom(drawerAtom);
  
  return <Drawer open={state === "emailout"}>asdfsadf</Drawer>;
}
