import { useCallback, useEffect, useState } from "react";
import {
  deleteAnalysisById,
  extractErrorMessage,
  fetchAnalyses,
} from "../services/api";

export function useAnalyses() {
  const [analyses, setAnalyses] = useState([]);
  const [stats, setStats] = useState({
    total_analyses: 0,
    average_score: 0,
    best_score: 0,
    top_skills: [],
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchAnalyses();
      setAnalyses(data.analyses || []);
      setStats(
        data.stats || {
          total_analyses: 0,
          average_score: 0,
          best_score: 0,
          top_skills: [],
        }
      );
    } catch (err) {
      setError(extractErrorMessage(err, "Failed to load analyses."));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const remove = useCallback(async (id) => {
    await deleteAnalysisById(id);
    setAnalyses((prev) => {
      const next = prev.filter((item) => item.id !== id);
      const total = next.length;
      const avg = total
        ? Math.round(
            (next.reduce((acc, a) => acc + a.overall_score, 0) / total) * 10
          ) / 10
        : 0;
      const best = total
        ? Math.max(...next.map((a) => a.overall_score))
        : 0;
      setStats((s) => ({
        ...s,
        total_analyses: total,
        average_score: avg,
        best_score: best,
      }));
      return next;
    });
  }, []);

  return { analyses, stats, loading, error, reload: load, remove };
}
