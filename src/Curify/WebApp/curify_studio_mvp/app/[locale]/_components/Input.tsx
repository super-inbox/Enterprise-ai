"use client";

import toast from "react-hot-toast";

interface Props {
  value: string;
  placeholder?: string;
  onChange: (value: string) => void;
  setValid: (valid: boolean) => void;
  rules?: {
    pattern: RegExp;
    errorMsg: string;
  }[];
}

export default function Input(props: Props) {
  const { value, placeholder, onChange, setValid, rules = [] } = props;

  const onBlur = () => {
    if (value) {
      for (const rule of rules) {
        if (!rule.pattern.test(value)) {
          toast.error(rule.errorMsg);
          setValid(false);
          return;
        }
      }
      setValid(true);
    }
  };

  return (
    <input
      value={value}
      onChange={(e) => onChange(e.target.value)}
      onBlur={onBlur}
      placeholder={placeholder}
      className={`
        transition duration-300
        outline-none shadow-[inset_0_0_0_1px_rgba(var(--c4-rgb),1)] 
        hover:shadow-[inset_0_0_0_1px_rgba(var(--p-blue-hover-rgb),1)] 
        focus:shadow-[inset_0_0_0_1px_rgba(var(--p-blue-rgb),1)]
        min-w-60 placeholder-[var(--c4)] text-sm text-[var(--c2)] text-center py-3 rounded-[0.675rem]
      `}
    />
  );
}
