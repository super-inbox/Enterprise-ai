interface Props {
  type?: "normal" | "white-noborder";
  onClick: () => void;
  children: string;
}

export default function BtnN(props: Props) {
  const { type = "normal", onClick, children } = props;

  let colors = "text-white bg-[var(--p-blue)] hover:bg-[var(--p-blue-hover)]";
  if (type === "white-noborder") {
    colors = "text-[var(--c2)] bg-transparent hover:text-[var(--p-blue)]";
  }

  return (
    <button
      className={`
        cursor-pointer
        transition duration-100
        ${colors}
        font-medium text-sm px-5 py-3 rounded-lg
      `}
      onClick={onClick}
    >
      {children}
    </button>
  );
}
