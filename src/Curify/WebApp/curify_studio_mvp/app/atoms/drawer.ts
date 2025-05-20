import { atom } from "jotai";

export type DrawerType = "signin" | "signup" | "emailout" | "emailin" | null;
export const drawerAtom = atom<DrawerType>(null);
