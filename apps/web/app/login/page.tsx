export default function LoginPage() {
  return (
    <main className="mx-auto flex min-h-screen w-full max-w-5xl items-center justify-center px-6 py-16">
      <div className="section-card w-full max-w-lg p-10">
        <div className="space-y-3">
          <p className="text-sm uppercase tracking-[0.3em] text-ember/80">
            Secure Academic ERP
          </p>
          <h1 className="text-3xl font-semibold text-white">Welcome back</h1>
          <p className="text-sm text-mist/70">
            Sign in with your institution credentials. Access is role-based and
            fully audited.
          </p>
        </div>
        <form className="mt-8 space-y-4">
          <div>
            <label className="text-xs uppercase tracking-[0.2em] text-mist/60">
              Email
            </label>
            <input
              type="email"
              placeholder="you@institution.edu"
              className="mt-2 w-full rounded-xl border border-white/10 bg-white/5 px-4 py-3 text-white placeholder:text-mist/40 focus:outline-none focus:ring-2 focus:ring-ember/60"
            />
          </div>
          <div>
            <label className="text-xs uppercase tracking-[0.2em] text-mist/60">
              Password
            </label>
            <input
              type="password"
              placeholder="••••••••"
              className="mt-2 w-full rounded-xl border border-white/10 bg-white/5 px-4 py-3 text-white placeholder:text-mist/40 focus:outline-none focus:ring-2 focus:ring-ember/60"
            />
          </div>
          <button
            type="button"
            className="cta-button w-full justify-center"
          >
            Sign In
          </button>
          <p className="text-xs text-mist/60">
            Forgot access? Contact your ERP administrator for recovery.
          </p>
        </form>
      </div>
    </main>
  );
}