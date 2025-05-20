"use client";

import toast from "react-hot-toast";
import Drawer from "../_layout_components/Drawer";
import { useAtom } from "jotai";
import { drawerAtom } from "@/app/atoms/drawer";

export default function SignDrawer() {
  const [state, setState] = useAtom(drawerAtom);

  return (
    <Drawer size="large" open={!!state?.includes('sign')}>
      <div>iofwjefiojiofgji</div>
    </Drawer>
  );
}
