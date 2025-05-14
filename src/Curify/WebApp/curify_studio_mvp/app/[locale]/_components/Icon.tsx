interface Props {
  name: string;
  size: number | string;
  fill?: string;
}

export default function Icon(props: Props) {
  const { name, size, fill } = props;
  const xlinkHref = `#icon-${name}`;

  return (
    <svg aria-hidden="true" width={size} height={size} fill={fill}>
      <use xlinkHref={xlinkHref} />
    </svg>
  );
}
