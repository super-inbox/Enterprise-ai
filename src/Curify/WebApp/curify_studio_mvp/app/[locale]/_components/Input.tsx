"use client";

import toast from "react-hot-toast";

interface Props {
  value: string;
  onChange: (v: string) => void;
  rules?: {
    pattern: RegExp;
    errorMsg: string;
  }[];
}

export default function Input(props: Props) {
  const { value, onChange, rules = [] } = props;

  const onBlur = () => {
    for (const rule of rules) {
      if (!rule.pattern.test(value)) {
        toast.error(rule.errorMsg);
        return;
      }
    }
  };

  return (
    <div className="space-y-1">
      <input
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onBlur={onBlur}
        className="w-full border p-2 rounded outline-none focus:ring"
      />
    </div>
  );
}
