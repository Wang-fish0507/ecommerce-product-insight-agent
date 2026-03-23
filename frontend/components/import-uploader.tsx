"use client";

import { useEffect, useState } from "react";
import { UploadCloud } from "lucide-react";

import { importReviews } from "@/lib/api";
import { useLanguage } from "@/lib/i18n";

import { Button } from "./ui/button";
import { Card } from "./ui/card";

export function ImportUploader() {
  const { m } = useLanguage();
  const [file, setFile] = useState<File | null>(null);
  const [status, setStatus] = useState<string>(m.uploader.defaultStatus);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setStatus(m.uploader.defaultStatus);
  }, [m.uploader.defaultStatus]);

  async function handleSubmit() {
    if (!file) {
      setStatus(m.uploader.missingFile);
      return;
    }
    try {
      setLoading(true);
      const result = await importReviews(file);
      setStatus(m.uploader.success(result.imported_reviews, result.imported_products, result.duplicate_reviews));
    } catch (error) {
      setStatus(error instanceof Error ? error.message : m.uploader.failed);
    } finally {
      setLoading(false);
    }
  }

  return (
    <Card className="overflow-hidden">
      <div className="rounded-[1.5rem] border border-dashed border-line bg-slate-50 p-8 text-center">
        <UploadCloud className="mx-auto h-10 w-10 text-slate-500" />
        <h3 className="mt-4 text-xl font-semibold">{m.uploader.title}</h3>
        <p className="mx-auto mt-2 max-w-xl text-sm leading-6 text-slate-600">{m.uploader.description}</p>
        <input
          className="mx-auto mt-6 block w-full max-w-md rounded-2xl border border-line bg-white px-4 py-3 text-sm"
          type="file"
          accept=".csv,.json"
          onChange={(event) => setFile(event.target.files?.[0] ?? null)}
        />
        <Button className="mt-4" variant="secondary" onClick={handleSubmit} disabled={loading}>
          {loading ? m.uploader.importing : m.uploader.start}
        </Button>
        <p className="mt-4 text-sm text-slate-600">{status}</p>
      </div>
    </Card>
  );
}
