export default function FeatureCard({
  title,
  description
}: {
  title: string;
  description: string;
}) {
  return (
    <div className="section-card flex h-full flex-col gap-3 p-6">
      <h3 className="text-xl font-semibold text-white">{title}</h3>
      <p className="text-sm text-mist/80">{description}</p>
    </div>
  );
}