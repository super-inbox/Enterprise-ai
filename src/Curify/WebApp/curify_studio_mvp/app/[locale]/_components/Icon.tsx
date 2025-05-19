// "use client";

import Image from "next/image";

interface Props {
  name: string;
  sizeLevel?: 3 | 6 | 15;
  className?: string;
}

export default function Icon(props: Props) {
  const { name, sizeLevel = 3, className } = props;

  const sizeMap = {
    3: "w-3 h-3",
    6: "w-6 h-6",
    15: "w-15 h-15",
  };

  const size = sizeMap[sizeLevel];

  return (
    <div className={`relative ${size} ${className}`}>
      <Image
        src={`/icons/${name}.svg`}
        alt={name}
        fill
        className="object-contain"
      />
    </div>
  );
}
