import { Send } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function ChatPage() {
  return (
    <main className="grid min-h-[calc(100vh-8rem)] grid-rows-[auto_1fr_auto] gap-4">
      <header className="border-b pb-4">
        <h1 className="text-2xl font-semibold">Conversation</h1>
        <p className="mt-1 text-sm text-muted-foreground">Chat orchestration will connect to OpenRouter later.</p>
      </header>
      <section className="rounded-lg border p-4 text-sm text-muted-foreground">No messages yet.</section>
      <form className="flex gap-2">
        <input
          className="min-h-10 flex-1 rounded-md border bg-background px-3 py-2 text-sm outline-none ring-offset-background placeholder:text-muted-foreground focus-visible:ring-2 focus-visible:ring-ring"
          placeholder="Message a digital twin"
          disabled
        />
        <Button type="button" disabled>
          <Send className="h-4 w-4" aria-hidden="true" />
        </Button>
      </form>
    </main>
  );
}
