"use client";

import Drawer from "../../../_layout_components/Drawer";
import { useAtom } from "jotai";
import { drawerAtom } from "@/app/atoms/drawer";
import Image from "next/image";
import Input from "../../../_components/Input";
import { useState } from "react";
import BtnN from "../../../_components/button/ButtonNormal";
import Link from "next/link";
import Icon from "../../../_components/Icon";
import Switcher from "./Switcher";

export default function SignDrawer() {
  const [state, setState] = useAtom(drawerAtom);

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const [emailValid, setEmailValid] = useState(false);
  const [passwordValid, setPasswordValid] = useState(false);

  return (
    <Drawer size="large" open={!!state?.includes("sign")}>
      <div className="relative w-45 aspect-[160/38.597]">
        <Image src="/logo.svg" alt="logo" fill className="object-contain" />
      </div>
      
      <div className="mt-3 mb-12 w-full">
        <Switcher
          children_1={<p>Join Curify to Globalize Your Videos</p>}
          children_2={<p>Continue Globalizing Your Videos</p>}
          is_up={state === "signin"}
        />
      </div>

      <div className="flex flex-col gap-3">
        {/* email */}
        <Switcher
          children_1={
            <Input
              value={email}
              placeholder="Email"
              onChange={setEmail}
              setValid={setEmailValid}
              rules={[
                {
                  pattern: /^[^\s@]+@[^\s@]+\.[^\s@]+$/,
                  errorMsg: "Please enter a valid email address.",
                },
              ]}
            />
          }
          children_2={
            <Input
              value={email}
              placeholder="Email"
              onChange={setEmail}
              setValid={setEmailValid}
              rules={[
                {
                  pattern: /^[^\s@]+@[^\s@]+\.[^\s@]+$/,
                  errorMsg: "Please enter a valid email address.",
                },
              ]}
            />
          }
          mask
          is_up={state === "signin"}
        />

        <Switcher
          children_1={
            <Input
              value={password}
              placeholder="Password"
              onChange={setPassword}
              setValid={setPasswordValid}
              rules={[
                {
                  pattern: /^.{6,}$/,
                  errorMsg: "Password must be at least 6 characters.",
                },
              ]}
            />
          }
          children_2={
            <Input
              value={password}
              placeholder="Password"
              onChange={setPassword}
              setValid={setPasswordValid}
              rules={[
                {
                  pattern: /^.{6,}$/,
                  errorMsg: "Password must be at least 6 characters.",
                },
              ]}
            />
          }
          mask
          is_up={state === "signin"}
        />

        <Switcher
          children_1={
            <div className="flex items-center justify-between">
              <BtnN
                disabled={!(emailValid && passwordValid)}
                onClick={() => console.log(1)}
              >
                Sign Up
              </BtnN>
              <div className="flex items-center">
                <p className="mr-3">or</p>
                <BtnN
                  whiteConfig={["no-highlight", "custom"]}
                  onClick={() => {}}
                >
                  <div className="p-3">
                    <Icon size={5} name="google" />
                  </div>
                </BtnN>
              </div>
            </div>
          }
          children_2={
            <div className="flex items-center justify-between">
              <BtnN
                disabled={!(emailValid && passwordValid)}
                onClick={() => console.log(1)}
              >
                Sign In
              </BtnN>
              <div className="flex items-center">
                <p className="mr-3">or</p>
                <BtnN
                  whiteConfig={["no-highlight", "custom"]}
                  onClick={() => {}}
                >
                  <div className="p-3">
                    <Icon size={5} name="google" />
                  </div>
                </BtnN>
              </div>
            </div>
          }
          mask
          is_up={state === "signin"}
        />
      </div>

      <div className="mt-6 mb-18 w-full">
        <Switcher
          children_1={
            <p>
              Already have an account?{" "}
              <button
                className="bg-white border-none text-[var(--p-blue)] cursor-pointer"
                onClick={() => setState("signin")}
              >
                Sign In
              </button>
            </p>
          }
          children_2={
            <p>
              Don’t have an account?{" "}
              <button
                className="bg-white border-none text-[var(--p-blue)] cursor-pointer"
                onClick={() => setState("signup")}
              >
                Sign Up
              </button>
            </p>
          }
          is_up={state === "signin"}
        />
      </div>

      <p className="text-[var(--c4)] text-center -mb-6">
        By using Curify, you agree to our
        <br />
        <Link className="underline" href={""}>
          Terms of Service
        </Link>{" "}
        and{" "}
        <Link className="underline" href={""}>
          Privacy Policy
        </Link>
      </p>
    </Drawer>
  );
}
