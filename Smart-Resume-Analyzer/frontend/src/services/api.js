import axios from "axios";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, "") || "/api";

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000,
});

export function extractErrorMessage(err, fallback = "Something went wrong.") {
  if (err?.response?.data?.error) {
    return err.response.data.error;
  }
  if (err?.message) {
    return err.message;
  }
  return fallback;
}

export async function checkHealth() {
  const { data } = await apiClient.get("/health");
  return data;
}

export async function analyzeResume(formData, onUploadProgress) {
  const { data } = await apiClient.post("/analyze", formData, {
    headers: { "Content-Type": "multipart/form-data" },
    onUploadProgress: (progressEvent) => {
      if (onUploadProgress && progressEvent.total) {
        const pct = Math.round(
          (progressEvent.loaded * 100) / progressEvent.total
        );
        onUploadProgress(pct);
      }
    },
  });
  return data.analysis;
}

export async function fetchAnalyses() {
  const { data } = await apiClient.get("/analyses");
  return data;
}

export async function fetchAnalysisById(id) {
  const { data } = await apiClient.get(`/analyses/${id}`);
  return data.analysis;
}

export async function deleteAnalysisById(id) {
  const { data } = await apiClient.delete(`/analyses/${id}`);
  return data;
}

export async function downloadAnalysisReport(id, originalFilename = "resume") {
  const response = await apiClient.get(`/analyses/${id}/report`, {
    responseType: "blob",
  });
  const blob = new Blob([response.data], { type: "application/pdf" });
  const url = window.URL.createObjectURL(blob);
  const stem = originalFilename.replace(/\.[^/.]+$/, "") || "resume";
  const link = document.createElement("a");
  link.href = url;
  link.setAttribute("download", `analysis-report-${stem}.pdf`);
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
}
