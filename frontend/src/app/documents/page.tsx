import { Upload } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function DocumentsPage() {
  return (
    <main className="space-y-6">
      <div className="flex items-center justify-between gap-4 border-b pb-5">
        <div>
          <h1 className="text-2xl font-semibold">Documents</h1>
          <p className="mt-1 text-sm text-muted-foreground">Document upload and ingestion hooks will live here.</p>
        </div>
        <Button>
          <Upload className="mr-2 h-4 w-4" aria-hidden="true" />
          Upload
        </Button>
      </div>
      <div className="rounded-lg border border-dashed p-8 text-sm text-muted-foreground">
        No document pipeline has been implemented yet.
      </div>
    </main>
  );
}
