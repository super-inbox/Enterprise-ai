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

        bg-[linear-gradient(180deg,_#004FFF,_#5700FF)]
        bg-[length:200%_200%]
        hover:bg-[position:0%_0%]

        ${
          active
            ? `bg-[position:0%_0%]
                shadow-[inset_0_1px_0_0_rgba(255,255,255,0.5),_inset_0_0_1px_0_rgba(255,255,255,0.5)]`
            : `bg-[position:100%_100%]
                shadow-[inset_0_1px_0_0_rgba(255,255,255,0.25),_inset_0_0_1px_0_rgba(255,255,255,0.25)]
                hover:shadow-[inset_0_1px_0_0_rgba(255,255,255,0.5),_inset_0_0_1px_0_rgba(255,255,255,0.5)]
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
