import clsx from "clsx";

export default function StatCard({
  label,
  value,
  className
}: {
  label: string;
  value: string;
  className?: string;
}) {
  return (
    <div
      className={clsx(
        "section-card flex flex-col gap-2 p-6",
        className
      )}
    >
      <span className="text-sm uppercase tracking-[0.2em] text-mist/60">
        {label}
      </span>
      <span className="text-3xl font-semibold text-white">{value}</span>
    </div>
  );
}