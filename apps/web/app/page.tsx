import FeatureCard from "../components/FeatureCard";
import SectionTitle from "../components/SectionTitle";
import StatCard from "../components/StatCard";

const features = [
  {
    title: "Secure Access Control",
    description:
      "JWT-based auth with refresh tokens, RBAC dashboards, and audit logging across critical actions."
  },
  {
    title: "Student Lifecycle",
    description:
      "Admissions, document verification, auto roll numbers, enrollment tracking, and graduation status."
  },
  {
    title: "Finance & Ledger",
    description:
      "Fee structures, installments, scholarships, debit-credit ledger, and instant balance views."
  },
  {
    title: "Academics",
    description:
      "Attendance tracking, marks entry, GPA/CGPA calculations, and marksheet exports."
  }
];

export default function HomePage() {
  return (
    <main className="mx-auto flex w-full max-w-6xl flex-col gap-16 px-6 py-16">
      <section className="relative overflow-hidden rounded-[32px] border border-white/10 bg-gradient-to-br from-white/5 via-white/0 to-white/10 p-10 md:p-16">
        <div className="glow-ring" />
        <div className="flex flex-col gap-8">
          <div className="space-y-4">
            <p className="text-sm uppercase tracking-[0.4em] text-ember/80">
              Secure Academic ERP
            </p>
            <h1 className="text-4xl font-semibold text-white md:text-6xl">
              Academic operations, locked down and finally visible.
            </h1>
            <p className="max-w-2xl text-base text-mist/80 md:text-lg">
              A modern ERP built around audit trails, financial transparency, and
              role-aware dashboards. Everything from admissions to graduation
              flows through a single secure system.
            </p>
          </div>
          <div className="flex flex-wrap gap-4">
            <a className="cta-button" href="/login">
              Launch ERP
            </a>
            <a
              className="inline-flex items-center justify-center rounded-full border border-white/20 px-6 py-3 text-base font-semibold text-white/80 transition hover:border-white/40"
              href="/dashboard"
            >
              View Dashboard
            </a>
          </div>
        </div>
      </section>

      <section className="grid gap-6 md:grid-cols-3">
        <StatCard label="Active Students" value="2,340" />
        <StatCard label="Fees Collected" value="?4.6 Cr" />
        <StatCard label="Audit Events" value="18,240" />
      </section>

      <section className="grid gap-6 md:grid-cols-[1.2fr_1fr]">
        <div className="section-card p-8">
          <SectionTitle
            eyebrow="Core Modules"
            title="Everything critical, nothing bloated."
          />
          <p className="mt-6 text-base text-mist/80">
            The system ships with the modules your institution needs to operate
            securely: admissions, faculty load tracking, attendance, exams, and
            a financial ledger that balances every debit and credit.
          </p>
          <div className="mt-8 grid gap-4 md:grid-cols-2">
            {features.map((feature) => (
              <FeatureCard
                key={feature.title}
                title={feature.title}
                description={feature.description}
              />
            ))}
          </div>
        </div>
        <div className="section-card flex flex-col gap-6 p-8">
          <SectionTitle eyebrow="Security" title="Visibility with guardrails." />
          <ul className="space-y-3 text-sm text-mist/80">
            <li>Role-based dashboards for admin, faculty, finance, and students.</li>
            <li>Audit trail for logins, fee edits, marks updates, and profile changes.</li>
            <li>Rate-limited authentication with encrypted sensitive fields.</li>
          </ul>
          <div className="mt-auto rounded-2xl border border-white/10 bg-white/5 p-6">
            <p className="text-sm uppercase tracking-[0.3em] text-ember/70">
              Recommended Stack
            </p>
            <p className="mt-3 text-base text-white">
              FastAPI, PostgreSQL, Next.js, and modular services built for scale.
            </p>
          </div>
        </div>
      </section>
    </main>
  );
}