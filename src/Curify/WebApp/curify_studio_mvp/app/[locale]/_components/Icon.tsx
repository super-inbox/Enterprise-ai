// "use client";

import Image from "next/image";

interface Props {
  name: string;
  size?: 3 | 5 | 6 | 15;
  className?: string;
}

export default function Icon(props: Props) {
  const { name, size = 3, className } = props;

  const sizeMap = {
    3: "w-3 h-3",
    5: "w-5 h-5",
    6: "w-6 h-6",
    15: "w-15 h-15",
  };

  const sizeLevel = sizeMap[size];

  return (
    <div className={`relative ${sizeLevel}${className ? ` ${className}` : ""}`}>
      <Image
        src={`/icons/${name}.svg`}
        alt={name}
        fill
        className="object-contain"
      />
    </div>
  );
}
