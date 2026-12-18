
import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowLeft,
  BookOpen,
  CheckCircle2,
  Clock,
  FileText,
  GraduationCap,
  Image as ImageIcon,
  LoaderCircle,
  RefreshCw,
  Upload,
  XCircle,
} from "lucide-react";

import api from "../services/api";

const MAX_FILE_SIZE = 10 * 1024 * 1024;

const ALLOWED_EXTENSIONS = [".pdf", ".jpg", ".jpeg", ".png"];

function StatusBadge({ status }) {
  const styles = {
    PENDING: "bg-amber-100 text-amber-800",
    APPROVED: "bg-green-100 text-green-800",
    REJECTED: "bg-red-100 text-red-800",
  };

  const icons = {
    PENDING: <Clock size={14} />,
    APPROVED: <CheckCircle2 size={14} />,
    REJECTED: <XCircle size={14} />,
  };

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-semibold ${
        styles[status] || "bg-gray-100 text-gray-700"
      }`}
    >
      {icons[status]}
      {status || "UNKNOWN"}
    </span>
  );
}

export default function StudentResults() {
  const [file, setFile] = useState(null);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const loadResults = useCallback(async () => {
    try {
      setLoading(true);

      const { data } = await api.get("/results/my");

      setResults(data.results || []);
      setError("");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load your uploaded results."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadResults();
  }, [loadResults]);

  function selectFile(event) {
    const selected = event.target.files?.[0];

    setError("");
    setMessage("");

    if (!selected) {
      setFile(null);
      return;
    }

    const extension = selected.name
      .substring(selected.name.lastIndexOf("."))
      .toLowerCase();

    if (!ALLOWED_EXTENSIONS.includes(extension)) {
      setFile(null);
      setError("Only PDF, JPG, JPEG and PNG files are allowed.");
      event.target.value = "";
      return;
    }

    if (selected.size > MAX_FILE_SIZE) {
      setFile(null);
      setError("File size must not exceed 10 MB.");
      event.target.value = "";
      return;
    }

    if (selected.size === 0) {
      setFile(null);
      setError("The selected file is empty.");
      event.target.value = "";
      return;
    }

    setFile(selected);
  }

  async function uploadResult(event) {
    event.preventDefault();

    if (!file) {
      setError("Please select your VTU result file.");
      return;
    }

    try {
      setUploading(true);
      setError("");
      setMessage("");

      const formData = new FormData();
      formData.append("file", file);

      const { data } = await api.post(
        "/results/upload",
        formData
      );

      setMessage(
        `${data.message} ${
          data.extraction?.subjects_found ?? 0
        } subjects extracted.`
      );

      setFile(null);

      const input = document.getElementById("result-file");
      if (input) input.value = "";

      await loadResults();
    } catch (err) {
      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : detail?.message || "Upload failed. Please try again."
      );
    } finally {
      setUploading(false);
    }
  }

  const isImage = file
    ? [".jpg", ".jpeg", ".png"].includes(
        file.name.substring(file.name.lastIndexOf(".")).toLowerCase()
      )
    : false;

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-5 py-4">
          <Link
            to="/student"
            className="flex items-center gap-2 font-bold text-xl text-slate-900"
          >
            <GraduationCap className="text-blue-600" size={28} />
            Edu<span className="text-blue-600">Track</span>
          </Link>

          <Link
            to="/student"
            className="flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium text-slate-600 hover:bg-slate-100"
          >
            <ArrowLeft size={17} />
            Dashboard
          </Link>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-5 py-8">
        <div className="mb-8">
          <p className="text-sm font-semibold uppercase tracking-wider text-blue-600">
            Student Portal
          </p>

          <h1 className="mt-2 text-3xl font-bold text-slate-900">
            Academic Results
          </h1>

          <p className="mt-2 text-slate-500">
            Upload your official VTU marks card and track its verification status.
          </p>
        </div>

        <div className="grid gap-6 lg:grid-cols-[1fr_1.2fr]">
          <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <div className="mb-5 flex items-center gap-3">
              <div className="rounded-xl bg-blue-50 p-3 text-blue-600">
                <Upload size={23} />
              </div>

              <div>
                <h2 className="font-bold text-lg text-slate-900">
                  Upload VTU Result
                </h2>

                <p className="text-sm text-slate-500">
                  PDF, JPG, JPEG or PNG · Maximum 10 MB
                </p>
              </div>
            </div>

            <form onSubmit={uploadResult}>
              <label
                htmlFor="result-file"
                className="flex min-h-48 cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-slate-300 bg-slate-50 p-6 text-center transition hover:border-blue-500 hover:bg-blue-50"
              >
                {isImage ? (
                  <ImageIcon size={38} className="mb-3 text-blue-600" />
                ) : (
                  <FileText size={38} className="mb-3 text-blue-600" />
                )}

                <span className="break-all font-semibold text-slate-800">
                  {file ? file.name : "Choose your VTU result file"}
                </span>

                <span className="mt-2 text-sm text-slate-500">
                  {file
                    ? `${(file.size / (1024 * 1024)).toFixed(2)} MB`
                    : "Click here to browse files"}
                </span>

                <input
                  id="result-file"
                  type="file"
                  accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png"
                  onChange={selectFile}
                  className="hidden"
                />
              </label>

              <div className="mt-5 rounded-lg bg-blue-50 p-4 text-sm text-blue-800">
                <p className="font-semibold">Before uploading</p>

                <ul className="mt-2 list-disc space-y-1 pl-5">
                  <li>Upload your official VTU result marks card.</li>
                  <li>Make sure your USN is clearly visible.</li>
                  <li>Upload a clear, readable PDF or image.</li>
                  <li>Only upload your own result.</li>
                  <li>Maximum file size is 10 MB.</li>
                </ul>
              </div>

              {error && (
                <div className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">
                  {typeof error === "string"
                    ? error
                    : "Unable to process the request."}
                </div>
              )}

              {message && (
                <div className="mt-4 rounded-lg bg-green-50 p-3 text-sm text-green-700">
                  {message}
                </div>
              )}

              <button
                type="submit"
                disabled={!file || uploading}
                className="mt-5 flex w-full items-center justify-center gap-2 rounded-xl bg-blue-600 px-5 py-3 font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {uploading ? (
                  <>
                    <LoaderCircle className="animate-spin" size={19} />
                    Uploading and extracting...
                  </>
                ) : (
                  <>
                    <Upload size={19} />
                    Upload Result
                  </>
                )}
              </button>
            </form>
          </section>

          <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <div className="mb-5 flex items-center justify-between gap-3">
              <div>
                <h2 className="font-bold text-lg text-slate-900">
                  My Uploaded Results
                </h2>

                <p className="mt-1 text-sm text-slate-500">
                  Track your result verification.
                </p>
              </div>

              <button
                type="button"
                onClick={loadResults}
                disabled={loading}
                className="rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-slate-50"
                title="Refresh results"
              >
                <RefreshCw
                  size={18}
                  className={loading ? "animate-spin" : ""}
                />
              </button>
            </div>

            {loading ? (
              <div className="flex items-center justify-center gap-2 py-16 text-slate-500">
                <LoaderCircle className="animate-spin" />
                Loading results...
              </div>
            ) : results.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-16 text-center">
                <BookOpen size={42} className="mb-3 text-slate-300" />

                <h3 className="font-semibold text-slate-700">
                  No results uploaded yet
                </h3>

                <p className="mt-2 text-sm text-slate-500">
                  Your uploaded VTU marks cards will appear here.
                </p>
              </div>
            ) : (
              <div className="space-y-4">
                {results.map((result) => (
                  <article
                    key={result.id}
                    className="rounded-xl border border-slate-200 p-4"
                  >
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <div className="flex min-w-0 items-center gap-3">
                        <div className="rounded-lg bg-blue-50 p-2 text-blue-600">
                          <FileText size={22} />
                        </div>

                        <div className="min-w-0">
                          <h3 className="break-all font-semibold text-slate-800">
                            {result.file_name}
                          </h3>

                          <p className="text-sm text-slate-500">
                            Semester {result.semester ?? "Not detected"}
                          </p>
                        </div>
                      </div>

                      <StatusBadge status={result.status} />
                    </div>

                    <div className="mt-4 grid grid-cols-2 gap-3 text-sm">
                      <div className="rounded-lg bg-slate-50 p-3">
                        <p className="text-slate-500">SGPA</p>
                        <p className="mt-1 font-semibold text-slate-800">
                          {result.sgpa ?? "Pending"}
                        </p>
                      </div>

                      <div className="rounded-lg bg-slate-50 p-3">
                        <p className="text-slate-500">Subjects extracted</p>
                        <p className="mt-1 font-semibold text-slate-800">
                          {result.subjects?.length ?? 0}
                        </p>
                      </div>
                    </div>

                    {result.admin_remarks && (
                      <p className="mt-3 rounded-lg bg-slate-50 p-3 text-sm text-slate-600">
                        <strong>Admin remarks:</strong>{" "}
                        {result.admin_remarks}
                      </p>
                    )}

                    <p className="mt-3 text-xs text-slate-400">
                      Uploaded:{" "}
                      {result.uploaded_at
                        ? new Date(result.uploaded_at).toLocaleString()
                        : "Date unavailable"}
                    </p>
                  </article>
                ))}
              </div>
            )}
          </section>
        </div>
      </main>
    </div>
  );
}
