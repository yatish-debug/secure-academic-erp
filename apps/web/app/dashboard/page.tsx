import SectionTitle from "../../components/SectionTitle";
import StatCard from "../../components/StatCard";

const quickActions = [
  "Approve admission requests",
  "Post fee charges",
  "Verify student documents",
  "Release exam results"
];

export default function DashboardPage() {
  return (
    <main className="mx-auto flex w-full max-w-6xl flex-col gap-10 px-6 py-16">
      <SectionTitle eyebrow="Admin Dashboard" title="Today at a glance" />
      <section className="grid gap-6 md:grid-cols-3">
        <StatCard label="Enrolled Students" value="1,920" />
        <StatCard label="Pending Fees" value="?82.4 L" />
        <StatCard label="Attendance Avg" value="92.6%" />
      </section>
      <section className="section-card grid gap-8 p-8 md:grid-cols-[1.2fr_1fr]">
        <div className="space-y-3">
          <h2 className="text-2xl font-semibold text-white">
            Operational priorities
          </h2>
          <p className="text-sm text-mist/70">
            Track what needs attention and keep the institution moving with
            secure, role-based workflows.
          </p>
          <div className="mt-6 grid gap-3">
            {quickActions.map((action) => (
              <div
                key={action}
                className="rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-mist/80"
              >
                {action}
              </div>
            ))}
          </div>
        </div>
        <div className="rounded-2xl border border-white/10 bg-gradient-to-br from-ember/20 via-white/5 to-transparent p-6">
          <p className="text-xs uppercase tracking-[0.3em] text-ember/80">
            Audit Trail
          </p>
          <h3 className="mt-4 text-2xl font-semibold text-white">
            247 events logged today
          </h3>
          <p className="mt-3 text-sm text-mist/80">
            Every login, fee adjustment, and marks update is captured and ready
            for compliance review.
          </p>
        </div>
      </section>
    </main>
  );
}