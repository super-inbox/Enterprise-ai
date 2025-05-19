"use client";

import BtnP from "../_components/button/ButtonPrimary";
import Icon from "../_components/Icon";

export default function Buttons() {
  return (
    <div className="flex">
      <BtnP onClick={() => {}}>Try Free</BtnP>
      <div className="w-9" />
      <BtnP type="google" onClick={() => {}}>
        <Icon name="google" sizeLevel={6} />
        <span className="ml-2.5">Sign in with Google</span>
      </BtnP>
    </div>
  );
}
