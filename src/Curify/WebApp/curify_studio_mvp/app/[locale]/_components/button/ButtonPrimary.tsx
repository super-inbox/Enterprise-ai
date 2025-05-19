"use client";

interface Props {
  type?: "normal" | "google";
  onClick: () => void;
  children: React.ReactNode;
}

export default function BtnP(props: Props) {
  const { type = "normal", onClick, children } = props;

  let colors = "text-white bg-[var(--p-blue)] hover:bg-[var(--p-blue-hover)]";
  if (type === "google") {
    colors =
      "text-[var(--c1)] bg-white border border-[var(--p-purple)] hover:text-[var(--p-blue)]";
  }

  return (
    <button
      className={`
        flex items-center
        cursor-pointer
        transition duration-300
        ${colors}
        font-bold text-xl px-9 py-4 rounded-xl
      `}
      onClick={onClick}
    >
      {children}
    </button>
  );
}
