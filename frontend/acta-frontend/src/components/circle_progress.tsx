function colorPercentage(x: number) {
  if (x < 5) {
    return "#f87171";
  } else if (x < 10) {
    return "#fb923c";
  } else if (x < 15) {
    return "#fde047";
  }
  return "#4ade80";
}

export function CircleProgress({
  value,
  size = 10,
}: {
  value: number;
  size?: number;
}) {
  return (
    <div className={`w-full flex items-center justify-center`}>
      <div className={`relative h-${size} w-${size}`}>
        <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 text-sm">
          {value}
        </div>
        <svg
          className="transform -rotate-90 absolute top-0 left-0 w-full h-full"
          height="100%"
          viewBox="0 0 100 100"
        >
          <circle
            cx="50"
            cy="50"
            r="40"
            fill="transparent"
            stroke="#e5e7eb"
            strokeWidth="15"
          />
          <circle
            cx="50"
            cy="50"
            r="40"
            fill="transparent"
            stroke={colorPercentage(value)}
            strokeWidth="15"
            strokeDasharray="251.2"
            strokeDashoffset={251.2 * (1 - value / 20)}
          />
        </svg>
      </div>
    </div>
  );
}
