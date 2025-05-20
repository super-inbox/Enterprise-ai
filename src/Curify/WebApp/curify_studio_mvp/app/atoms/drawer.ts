import { atom } from "jotai";

export type DrawerType = "signin" | "signup" | "email" | null;
export const drawerAtom = atom<DrawerType>(null);
