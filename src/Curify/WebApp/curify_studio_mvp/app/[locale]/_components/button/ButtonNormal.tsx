interface Props {
  disabled?: boolean;
  whiteConfig?: (
    | "no-highlight"
    | "no-bg"
    | "no-border"
    | "no-hover"
    | "custom"
  )[];
  onClick: () => void;
  children: React.ReactNode;
}

export default function BtnN(props: Props) {
  const { disabled, whiteConfig, onClick, children } = props;

  let styles = "";
  if (whiteConfig) {
    styles = `text-[var(--c2)]`;
    if (!whiteConfig.includes("no-highlight")) {
      styles = `${styles} hover:text-[var(--p-blue)]`;
    }
    if (!whiteConfig.includes("no-bg")) {
      styles = `${styles} bg-white`;
    }
    if (!whiteConfig.includes("no-border")) {
      styles = `${styles} shadow-[inset_0_0_0_1px_rgba(var(--p-purple-rgb),1)]`;
    }
    if (!whiteConfig.includes("no-hover")) {
      styles = `${styles} hover:bg-[rgba(var(--c1-rgb),0.03)]`;
    }
    if (!whiteConfig.includes("custom")) {
      styles = `${styles} px-5 py-3`;
    }
  } else {
    styles = `text-white bg-[var(--p-blue)] hover:bg-[var(--p-blue-hover)] px-5 py-3`;
  }

  return (
    <button
      className={`
        cursor-pointer
        transition duration-100
        ${styles}
        font-medium text-sm rounded-lg
        disabled:bg-white
        disabled:text-[var(--c4)]
        disabled:shadow-[inset_0_0_0_1px_rgba(var(--c4-rgb),1)]
        disabled:cursor-not-allowed
      `}
      disabled={disabled}
      onClick={onClick}
    >
      {children}
    </button>
  );
}
