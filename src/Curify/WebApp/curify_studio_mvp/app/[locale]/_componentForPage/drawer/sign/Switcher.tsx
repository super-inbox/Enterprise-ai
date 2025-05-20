"use client";

interface Props {
  children_1: React.ReactNode;
  children_2: React.ReactNode;
  mask?: boolean;
  is_up: boolean;
}

export default function Switcher(props: Props) {
  const { children_1, children_2, mask, is_up } = props;
  return (
    <div
      className={`
        flex flex-col items-center text-center 
        transition duration-500 relative overflow-hidden
      `}
    >
      <div
        className={`w-full transition duration-500 absolute z-1 
          ${is_up ? "translate-y-full" : "translate-y-0"}
        `}
      >
        {children_1}
      </div>
      {mask && (
        <div
          className={`
          w-full h-11 bg-white transition-all duration-500 absolute z-2
          border-l border-l-[var(--c4)] border-r border-r-[var(--c4)]  
          ${!is_up ? "-top-11" : "top-[calc(100%)]"}
        `}
        />
      )}
      <div
        className={`w-full transition duration-500 
          ${is_up ? "translate-y-0" : "-translate-y-full"}
        `}
      >
        {children_2}
      </div>
    </div>
  );
}
