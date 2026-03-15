import React, { useMemo, useState } from "react";
import {
  PieChart,
  Pie,
  Cell,
  Tooltip as RechartsTooltip,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  ResponsiveContainer
} from "recharts";
import { motion } from "framer-motion";

const API_BASE = "http://127.0.0.1:8000";

const sentimentColors = {
  positive: "#22c55e",
  neutral: "#eab308",
  negative: "#ef4444"
};

const containerVariants = {
  hidden: { opacity: 0, y: 24 },
  visible: (i = 0) => ({
    opacity: 1,
    y: 0,
    transition: { delay: 0.1 * i, duration: 0.6, ease: "easeOut" }
  })
};

function App() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [analysis, setAnalysis] = useState(null);

  const sentimentMetrics = useMemo(() => {
    if (!analysis?.sentiment_summary) return null;
    const s = analysis.sentiment_summary;
    return {
      healthScore: analysis.product_health_score ?? null,
      sentimentScore: s.sentiment_score ?? null,
      positivePct: s.positive_percentage ?? null,
      negativePct: s.negative_percentage ?? null,
      neutralPct: s.neutral_percentage ?? null
    };
  }, [analysis]);

  const sentimentPieData = useMemo(() => {
    if (!sentimentMetrics) return [];
    const { positivePct, neutralPct, negativePct } = sentimentMetrics;
    const parts = [
      { key: "positive", value: positivePct },
      { key: "neutral", value: neutralPct },
      { key: "negative", value: negativePct }
    ].filter((p) => typeof p.value === "number" && p.value > 0);
    return parts.map((p) => ({
      name: p.key.charAt(0).toUpperCase() + p.key.slice(1),
      value: p.value,
      key: p.key
    }));
  }, [sentimentMetrics]);

  const competitorBarData = useMemo(() => {
    const summary = analysis?.competitor_price_comparison;
    if (!summary) return [];
    const competitors = summary.competitors || [];
    return competitors.map((c) => ({
      name: c.platform,
      value: c.price
    }));
  }, [analysis]);

  const averageMarketPrice = useMemo(() => {
    const summary = analysis?.competitor_price_comparison;
    return summary?.average_competitor_price ?? null;
  }, [analysis]);

  const handleRunAnalysis = async () => {
    setError(null);
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/market-analysis`);
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.detail || "Failed to run market analysis");
      }
      const data = await res.json();
      setAnalysis(data);
    } catch (e) {
      setError(e.message);
      setAnalysis(null);
    } finally {
      setLoading(false);
    }
  };

  const healthScoreDisplay =
    sentimentMetrics?.healthScore != null ? sentimentMetrics.healthScore.toFixed(1) : "---";
  const positiveDisplay =
    sentimentMetrics?.positivePct != null ? `${sentimentMetrics.positivePct.toFixed(1)}%` : "---";
  const negativeDisplay =
    sentimentMetrics?.negativePct != null ? `${sentimentMetrics.negativePct.toFixed(1)}%` : "---";
  const avgPriceDisplay =
    averageMarketPrice != null ? `${averageMarketPrice.toFixed(2)}` : "---";

  return (
    <div className="min-h-screen text-slate-50 bg-hero-gradient">
      <div className="max-w-7xl mx-auto px-4 py-6 sm:py-10 space-y-6">
        <header className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <motion.h1
              className="text-3xl sm:text-4xl font-semibold tracking-tight gradient-text"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6 }}
            >
              MarketMind AI
            </motion.h1>
            <motion.p
              className="mt-2 text-slate-300 max-w-xl text-sm sm:text-base"
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1, duration: 0.6 }}
            >
              Autonomous Competitive Intelligence Dashboard that turns live market signals into
              executive-ready strategy.
            </motion.p>
          </div>
          <motion.div
            className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3"
            initial={{ opacity: 0, y: -12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.15, duration: 0.5 }}
          >
            <div className="glass-chip px-3 py-1.5 flex items-center gap-2 text-xs text-sky-300 self-start">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              Signals: reviews, complaints, prices, Gemini strategy
            </div>
            <button
              onClick={handleRunAnalysis}
              disabled={loading}
              className="inline-flex items-center justify-center rounded-2xl bg-sky-500/90 hover:bg-sky-400 text-xs sm:text-sm font-medium px-4 py-2 shadow-lg shadow-sky-500/40 transition disabled:opacity-60 disabled:cursor-not-allowed"
            >
              {loading ? "Running Market Analysis…" : "Run Market Analysis"}
            </button>
          </motion.div>
        </header>

        {error && (
          <motion.div
            className="glass-panel px-4 py-3 border-red-500/40 text-sm text-red-200"
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
          >
            {error}
          </motion.div>
        )}

        <main className="space-y-6">
          {/* Metric cards */}
          <motion.section
            className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4"
            variants={containerVariants}
            initial="hidden"
            animate="visible"
            custom={0}
          >
            <div className="glass-panel p-4 flex flex-col gap-1.5">
              <span className="text-[11px] uppercase tracking-wide text-slate-400">
                Product Health Score
              </span>
              <span className="text-2xl font-semibold text-slate-50">{healthScoreDisplay}</span>
              <span className="text-[11px] text-slate-500">
                Weighted blend of sentiment, pricing, and complaints
              </span>
            </div>
            <div className="glass-panel p-4 flex flex-col gap-1.5">
              <span className="text-[11px] uppercase tracking-wide text-emerald-300/80">
                Positive Sentiment
              </span>
              <span className="text-2xl font-semibold text-emerald-300">
                {positiveDisplay}
              </span>
              <span className="text-[11px] text-slate-500">
                Share of reviews classified as positive
              </span>
            </div>
            <div className="glass-panel p-4 flex flex-col gap-1.5">
              <span className="text-[11px] uppercase tracking-wide text-rose-300/80">
                Negative Sentiment
              </span>
              <span className="text-2xl font-semibold text-rose-300">
                {negativeDisplay}
              </span>
              <span className="text-[11px] text-slate-500">
                Indicates intensity of customer pain points
              </span>
            </div>
            <div className="glass-panel p-4 flex flex-col gap-1.5">
              <span className="text-[11px] uppercase tracking-wide text-sky-300/80">
                Average Market Price
              </span>
              <span className="text-2xl font-semibold text-sky-300">{avgPriceDisplay}</span>
              <span className="text-[11px] text-slate-500">
                Average price across tracked competitors
              </span>
            </div>
          </motion.section>

          <div className="grid gap-6 xl:grid-cols-[1.4fr,1.1fr] items-start">
            {/* Charts */}
            <section className="space-y-6">
              <motion.div
                className="glass-panel p-5 sm:p-6 space-y-4"
                variants={containerVariants}
                initial="hidden"
                animate="visible"
                custom={1}
              >
                <div className="flex items-center justify-between gap-3">
                  <div>
                    <h2 className="text-lg font-semibold text-slate-50 flex items-center gap-2">
                      <span className="inline-flex h-8 w-8 items-center justify-center rounded-2xl bg-emerald-500/15 text-emerald-300">
                        💬
                      </span>
                      Sentiment Landscape
                    </h2>
                    <p className="text-xs text-slate-400 mt-1">
                      Distribution of positive, neutral, and negative sentiment across all reviews.
                    </p>
                  </div>
                </div>

                <div className="grid gap-4 lg:grid-cols-[1.1fr,1fr] lg:items-center">
                  <div className="h-52 w-full">
                    {sentimentPieData.length ? (
                      <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                          <Pie
                            data={sentimentPieData}
                            dataKey="value"
                            nameKey="name"
                            innerRadius={40}
                            outerRadius={68}
                            paddingAngle={3}
                          >
                            {sentimentPieData.map((entry) => (
                              <Cell
                                key={entry.key}
                                fill={sentimentColors[entry.key]}
                              />
                            ))}
                          </Pie>
                          <RechartsTooltip
                            contentStyle={{
                              background: "#020617",
                              border: "1px solid rgba(148,163,184,0.5)",
                              borderRadius: "0.75rem",
                              fontSize: "0.7rem"
                            }}
                          />
                        </PieChart>
                      </ResponsiveContainer>
                    ) : (
                      <div className="h-full flex items-center justify-center text-slate-600 text-[11px] text-center px-4">
                        Run market analysis to see sentiment distribution.
                      </div>
                    )}
                  </div>
                  <div className="space-y-3 text-xs">
                    <h3 className="text-slate-300 font-medium">Signal summary</h3>
                    <ul className="space-y-1.5 text-slate-400">
                      <li>
                        <span className="inline-block w-2 h-2 rounded-full bg-emerald-400 mr-2" />
                        Stronger green band indicates a healthier reputation.
                      </li>
                      <li>
                        <span className="inline-block w-2 h-2 rounded-full bg-rose-400 mr-2" />
                        Larger red slice highlights risk and potential churn.
                      </li>
                      <li>
                        Neutral share shows how many customers are indifferent or mixed.
                      </li>
                    </ul>
                  </div>
                </div>
              </motion.div>

              <motion.div
                className="glass-panel p-5 sm:p-6 space-y-4"
                variants={containerVariants}
                initial="hidden"
                animate="visible"
                custom={2}
              >
                <div className="flex items-center justify-between gap-3">
                  <div>
                    <h2 className="text-lg font-semibold text-slate-50 flex items-center gap-2">
                      <span className="inline-flex h-8 w-8 items-center justify-center rounded-2xl bg-indigo-500/15 text-indigo-300">
                        💹
                      </span>
                      Competitor Price Landscape
                    </h2>
                    <p className="text-xs text-slate-400 mt-1">
                      How each tracked platform is priced relative to the market.
                    </p>
                  </div>
                </div>

                <div className="h-64 w-full">
                  {competitorBarData.length ? (
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={competitorBarData}>
                        <XAxis dataKey="name" stroke="#64748b" fontSize={10} />
                        <YAxis stroke="#64748b" fontSize={10} />
                        <RechartsTooltip
                          contentStyle={{
                            background: "#020617",
                            border: "1px solid rgba(148,163,184,0.5)",
                            borderRadius: "0.75rem",
                            fontSize: "0.7rem"
                          }}
                        />
                        <Bar dataKey="value" radius={[6, 6, 0, 0]} fill="#38bdf8" />
                      </BarChart>
                    </ResponsiveContainer>
                  ) : (
                    <div className="h-full flex items-center justify-center text-slate-600 text-[11px] text-center px-4">
                      Run market analysis to benchmark your price against competitors.
                    </div>
                  )}
                </div>
              </motion.div>
            </section>

            {/* Insights panel */}
            <section className="space-y-6">
              <motion.div
                className="glass-panel p-5 sm:p-6 space-y-4"
                variants={containerVariants}
                initial="hidden"
                animate="visible"
                custom={3}
              >
                <div className="flex items-center justify-between gap-3">
                  <div>
                    <h2 className="text-lg font-semibold text-slate-50 flex items-center gap-2">
                      <span className="inline-flex h-8 w-8 items-center justify-center rounded-2xl bg-rose-500/15 text-rose-300">
                        ❗
                      </span>
                      Top Complaints
                    </h2>
                    <p className="text-xs text-slate-400 mt-1">
                      The most frequent pain points detected in negative reviews.
                    </p>
                  </div>
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {analysis?.top_complaints?.length ? (
                    analysis.top_complaints.map((c) => (
                      <span
                        key={c}
                        className="glass-chip px-2.5 py-1 text-[10px] text-rose-100 border-rose-500/50 bg-rose-900/40"
                      >
                        {c}
                      </span>
                    ))
                  ) : (
                    <span className="text-[11px] text-slate-600">
                      Run analysis to surface recurring themes customers are unhappy about.
                    </span>
                  )}
                </div>
              </motion.div>

              <motion.div
                className="glass-panel p-5 sm:p-6 space-y-4"
                variants={containerVariants}
                initial="hidden"
                animate="visible"
                custom={4}
              >
                <div className="flex items-center justify-between gap-3">
                  <div>
                    <h2 className="text-lg font-semibold text-slate-50 flex items-center gap-2">
                      <span className="inline-flex h-8 w-8 items-center justify-center rounded-2xl bg-amber-500/15 text-amber-300">
                        🔔
                      </span>
                      Market Event Alerts
                    </h2>
                    <p className="text-xs text-slate-400 mt-1">
                      Correlated signals across sentiment and pricing that deserve leadership
                      attention.
                    </p>
                  </div>
                </div>
                <ul className="space-y-2 text-xs text-slate-300">
                  {analysis?.market_alerts?.length ? (
                    analysis.market_alerts.map((a, idx) => (
                      <li key={idx} className="flex gap-2 items-start">
                        <span className="mt-[3px] h-1.5 w-1.5 rounded-full bg-amber-300" />
                        <span className="text-slate-200">{a}</span>
                      </li>
                    ))
                  ) : (
                    <li className="text-slate-600 text-[11px]">
                      No alerts yet — run analysis to detect pricing and sentiment shifts.
                    </li>
                  )}
                </ul>
              </motion.div>

              <motion.div
                className="glass-panel p-5 sm:p-6 space-y-4"
                variants={containerVariants}
                initial="hidden"
                animate="visible"
                custom={5}
              >
                <div className="flex items-center justify-between gap-3">
                  <div>
                    <h2 className="text-lg font-semibold text-slate-50 flex items-center gap-2">
                      <span className="inline-flex h-8 w-8 items-center justify-center rounded-2xl bg-fuchsia-500/15 text-fuchsia-300">
                        🧠
                      </span>
                      AI Strategy Recommendations
                    </h2>
                    <p className="text-xs text-slate-400 mt-1">
                      Gemini turns raw signals into concrete, prioritized actions.
                    </p>
                  </div>
                </div>

                <div className="border border-slate-800/80 rounded-2xl bg-slate-950/40 min-h-[180px] max-h-[360px] overflow-auto p-4 text-xs leading-relaxed">
                  {analysis?.strategy_recommendations ? (
                    <div className="space-y-2">
                      {analysis.used_gemini ? (
                        <p className="text-[10px] text-emerald-400 mb-1">
                          Generated with live Gemini API
                        </p>
                      ) : (
                        <p className="text-[10px] text-slate-500 mb-1">
                          Using fallback template — configure `GEMINI_API_KEY` to enable live Gemini.
                        </p>
                      )}
                      <pre className="whitespace-pre-wrap font-mono text-[11px] text-slate-100">
                        {analysis.strategy_recommendations}
                      </pre>
                    </div>
                  ) : (
                    <div className="h-full flex flex-col items-center justify-center text-center gap-2 text-slate-500">
                      <span className="text-2xl">✨</span>
                      <p className="text-[11px] max-w-xs">
                        Click{" "}
                        <span className="text-sky-300 font-medium">Run Market Analysis</span> to
                        generate a board-ready strategy from your signals.
                      </p>
                    </div>
                  )}
                </div>
              </motion.div>
            </section>
          </div>
        </main>
      </div>
    </div>
  );
}

export default App;

