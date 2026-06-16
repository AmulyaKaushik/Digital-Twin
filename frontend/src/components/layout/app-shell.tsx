import Link from "next/link";
import { Bot, FileText, LayoutDashboard, MessageSquare, Settings, UserRound } from "lucide-react";

const navigation = [
  { href: "/", label: "Dashboard", icon: LayoutDashboard },
  { href: "/twins", label: "Twins", icon: UserRound },
  { href: "/documents", label: "Documents", icon: FileText },
  { href: "/chat", label: "Chat", icon: MessageSquare },
  { href: "/settings", label: "Settings", icon: Settings },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen bg-background">
      <aside className="fixed inset-y-0 left-0 hidden w-64 border-r bg-card px-4 py-5 md:block">
        <Link href="/" className="flex items-center gap-2 text-lg font-semibold">
          <Bot className="h-6 w-6 text-primary" aria-hidden="true" />
          Digital Twin
        </Link>
        <nav className="mt-8 space-y-1">
          {navigation.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className="flex items-center gap-3 rounded-md px-3 py-2 text-sm text-muted-foreground transition hover:bg-muted hover:text-foreground"
            >
              <item.icon className="h-4 w-4" aria-hidden="true" />
              {item.label}
            </Link>
          ))}
        </nav>
      </aside>
      <div className="md:pl-64">
        <header className="sticky top-0 z-10 flex h-14 items-center border-b bg-background/95 px-4 backdrop-blur md:hidden">
          <Link href="/" className="flex items-center gap-2 font-semibold">
            <Bot className="h-5 w-5 text-primary" aria-hidden="true" />
            Digital Twin
          </Link>
        </header>
        <div className="mx-auto max-w-6xl px-4 py-6 pb-24 sm:px-6 md:pb-6 lg:px-8">{children}</div>
        <nav className="fixed inset-x-0 bottom-0 z-20 grid grid-cols-5 border-t bg-background md:hidden">
          {navigation.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className="flex h-16 flex-col items-center justify-center gap-1 text-xs text-muted-foreground"
            >
              <item.icon className="h-4 w-4" aria-hidden="true" />
              <span>{item.label}</span>
            </Link>
          ))}
        </nav>
      </div>
    </div>
  );
}
