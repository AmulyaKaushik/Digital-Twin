import { UserRound } from "lucide-react";

export default function TwinsPage() {
  return (
    <main className="space-y-6">
      <header className="border-b pb-5">
        <h1 className="text-2xl font-semibold">Twins</h1>
        <p className="mt-1 text-sm text-muted-foreground">Personality profiles will be managed from this area.</p>
      </header>
      <div className="rounded-lg border p-6">
        <UserRound className="h-8 w-8 text-primary" aria-hidden="true" />
        <p className="mt-4 text-sm text-muted-foreground">No digital twins have been created yet.</p>
      </div>
    </main>
  );
}
