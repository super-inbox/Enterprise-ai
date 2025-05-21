"use client";

interface Props {
  active: boolean;
  onClick: () => void;
  className?: string;
  children: React.ReactNode;
}

export default function BtnSp(props: Props) {
  const { active, onClick, className, children } = props;

  return (
    <button
      className={`
        flex items-center
        cursor-pointer
        transition-all duration-500
        font-bold text-white text-base px-9 py-4 rounded-full 

        bg-[linear-gradient(180deg,_#5700FF,_#004FFF)]
        bg-[length:200%_200%]

        ${
          active
            ? `
                bg-[position:100%_100%]
                shadow-[inset_0_1px_0_0_rgba(255,255,255,0.6),_inset_0_0_1px_0_rgba(255,255,255,0.6)]
                hover:shadow-[inset_0_1px_0_0_rgba(255,255,255,0.6),_inset_0_0_1px_0_rgba(255,255,255,0.6),_0_0_10px_rgba(var(--p-blue-rgb),0.8)]
              `
            : `
                bg-[position:0%_0%]
                hover:bg-[position:50%_50%]
                shadow-[inset_0_1px_0_0_rgba(255,255,255,0.1),_inset_0_0_1px_0_rgba(255,255,255,0.1)]
                hover:shadow-[inset_0_1px_0_0_rgba(255,255,255,0.35),_inset_0_0_1px_0_rgba(255,255,255,0.35)]
              `
        }
        ${className}
      `}
      onClick={onClick}
    >
      {children}
    </button>
  );
}
