import clsx from "clsx";

export default function SectionTitle({
  eyebrow,
  title,
  className
}: {
  eyebrow: string;
  title: string;
  className?: string;
}) {
  return (
    <div className={clsx("space-y-2", className)}>
      <p className="text-sm uppercase tracking-[0.3em] text-ember/80">
        {eyebrow}
      </p>
      <h2 className="text-3xl font-semibold text-white md:text-4xl">
        {title}
      </h2>
    </div>
  );
}