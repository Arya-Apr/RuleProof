// Check the backend on every visit, never at build time.
export const dynamic = "force-dynamic";

type Health = { api: boolean; database: boolean };

async function getHealth(): Promise<Health> {
  try {
    const url = `${process.env.API_URL ?? "http://localhost:8000"}/api/health`;
    // The backend answers 503 with the same fields when the database is down.
    const response = await fetch(url, { cache: "no-store", signal: AbortSignal.timeout(6000) });
    return (await response.json()) as Health;
  } catch {
    return { api: false, database: false };
  }
}

function Row({ name, ok }: { name: string; ok: boolean }) {
  return (
    <li>
      <span>{name}</span>
      <strong className={ok ? "ok" : "bad"}>{ok ? "✓ Working" : "✗ Not reachable"}</strong>
    </li>
  );
}

export default async function Home() {
  const health = await getHealth();
  return (
    <main>
      <h1>RuleProof</h1>
      <p className="lead">Which rules in a policy are really enforced, and which are not.</p>

      <section aria-labelledby="system">
        <h2 id="system">System check</h2>
        <ul>
          <Row name="Backend" ok={health.api} />
          <Row name="Database" ok={health.database} />
        </ul>
      </section>

      <section aria-labelledby="results">
        <h2 id="results">Results</h2>
        <p>No results yet. The policy, the rules and the test claims come first.</p>
      </section>
    </main>
  );
}
