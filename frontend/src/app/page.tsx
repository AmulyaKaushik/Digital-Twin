import { Activity, Database, FileText, MessageSquare } from "lucide-react";
import { Button } from "@/components/ui/button";

const stats = [
  { label: "Documents", value: "0", icon: FileText },
  { label: "Memories", value: "0", icon: Database },
  { label: "Conversations", value: "0", icon: MessageSquare },
  { label: "System Status", value: "Ready", icon: Activity },
];

export default function DashboardPage() {
  return (
    <main className="space-y-8">
      <section className="flex flex-col gap-4 border-b pb-6 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-3xl font-semibold tracking-normal">Digital Twin</h1>
          <p className="mt-2 max-w-2xl text-sm text-muted-foreground">
            Architecture scaffold for document ingestion, memory retrieval, and personality simulation.
          </p>
        </div>
        <Button>New Twin</Button>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((item) => (
          <div key={item.label} className="rounded-lg border bg-card p-4">
            <div className="flex items-center justify-between gap-3">
              <p className="text-sm text-muted-foreground">{item.label}</p>
              <item.icon className="h-4 w-4 text-primary" aria-hidden="true" />
            </div>
            <p className="mt-3 text-2xl font-semibold">{item.value}</p>
          </div>
        ))}
      </section>
    </main>
  );
}
