/**
 * useChartIntent — Smart chart detection from question + data shape
 *
 * Returns: { shouldChart, chartType, labels, values, label } or { shouldChart: false }
 *
 * shouldChart: boolean — whether to render a chart at all
 * chartType:   'bar' | 'pie' | 'line'
 * labels:      array of x-axis labels (e.g., department names)
 * values:      array of numeric values
 * label:       dataset label (e.g., 'Doctor Count')
 */

// ─── Keyword detection ───
const CHART_KEYWORDS = {
  bar:  ['bar chart', 'bar graph', 'bar', 'compare', 'comparison', 'top', 'rank', 'ranking', 'best', 'highest', 'lowest', 'most'],
  pie:  ['pie chart', 'pie', 'donut', 'distribution', 'breakdown', 'proportion', 'percentage', 'share', 'split'],
  line: ['line chart', 'line graph', 'trend', 'over time', 'timeline', 'monthly', 'daily', 'weekly', 'yearly', 'growth', 'progression', 'history'],
  any:  ['stats', 'statistics', 'visualize', 'visualization', 'chart', 'graph', 'plot', 'analytics', 'analyse', 'analyze'],
}

// Time-related column names → suggest line chart
const TIME_COLUMNS = ['date', 'month', 'year', 'week', 'day', 'time', 'period', 'quarter', 'created', 'modified']

/**
 * Detect if a column contains numeric data
 */
function isNumericColumn(col, rows) {
  if (!rows?.length) return false

  let numericCount = 0
  let total = 0

  for (const row of rows.slice(0, 10)) {  // sample first 10
    const v = row[col]
    if (v === null || v === undefined || v === '') continue
    total++

    // String numeric: "123", "1,234", "₹1,234"
    if (typeof v === 'string') {
      const cleaned = v.replace(/[₹,$\s,]/g, '').trim()
      if (cleaned && !isNaN(parseFloat(cleaned)) && isFinite(cleaned)) {
        numericCount++
      }
    } else if (typeof v === 'number') {
      numericCount++
    }
  }

  return total > 0 && (numericCount / total) >= 0.8
}

/**
 * Detect if a column name suggests time-series
 */
function isTimeColumn(col) {
  const low = String(col).toLowerCase()
  return TIME_COLUMNS.some(kw => low.includes(kw))
}

/**
 * Parse a value to number (handles "₹1,234.56" → 1234.56)
 */
function toNumber(v) {
  if (v === null || v === undefined) return null
  if (typeof v === 'number') return v
  if (typeof v === 'string') {
    const cleaned = v.replace(/[₹,$\s,]/g, '').trim()
    const n = parseFloat(cleaned)
    return isNaN(n) ? null : n
  }
  return null
}

/**
 * Main detection function
 */
export function detectChartIntent(question, columns, rows) {
  // Defaults
  const result = {
    shouldChart: false,
    chartType: null,
    labels: [],
    values: [],
    label: '',
  }

  // ── Data shape checks ──
  if (!rows?.length || rows.length < 2) return result          // need ≥2 rows
  if (!columns?.length || columns.length < 2) return result    // need ≥2 cols (label + value)
  if (rows.length > 50) return result                          // too many rows = table is better

  // Find numeric and label columns
  const numericCols = columns.filter(c => isNumericColumn(c, rows))
  const labelCols   = columns.filter(c => !numericCols.includes(c))

  if (numericCols.length === 0 || labelCols.length === 0) return result

  // Pick the first label col and first numeric col
  const labelCol = labelCols[0]
  const numericCol = numericCols[0]

  // ── Intent detection from question ──
  const q = String(question || '').toLowerCase()

  let chartType = null
  let explicitlyAsked = false

  // Strong signals first
  if (CHART_KEYWORDS.line.some(kw => q.includes(kw))) {
    chartType = 'line'
    explicitlyAsked = true
  } else if (CHART_KEYWORDS.pie.some(kw => q.includes(kw))) {
    chartType = 'pie'
    explicitlyAsked = true
  } else if (CHART_KEYWORDS.bar.some(kw => q.includes(kw))) {
    chartType = 'bar'
    explicitlyAsked = true
  } else if (CHART_KEYWORDS.any.some(kw => q.includes(kw))) {
    // generic chart request → smart pick below
    explicitlyAsked = true
  }

  // ── Smart default if user didn't specify type ──
  if (!chartType) {
    // Time-series → line
    if (isTimeColumn(labelCol)) {
      chartType = 'line'
    }
    // Few categories → pie (good for distribution)
    else if (rows.length <= 6 && q.match(/distribution|breakdown|proportion|share|percentage/i)) {
      chartType = 'pie'
    }
    // Everything else → bar (safest default)
    else {
      chartType = 'bar'
    }
  }

  // ── Decide whether to actually render a chart ──
  // Auto-chart if:
  //   1. Explicitly asked (stats/chart/visualize/etc.)
  //   2. Data shape is clean (1 label col + 1 numeric col + 2-20 rows)
  const cleanShape = (
    labelCols.length === 1 &&
    numericCols.length >= 1 &&
    rows.length >= 2 &&
    rows.length <= 20
  )

  const shouldChart = explicitlyAsked || cleanShape

  if (!shouldChart) return result

  // ── Build chart data ──
  const labels = rows.map(r => String(r[labelCol] ?? '—'))
  const values = rows.map(r => toNumber(r[numericCol]) ?? 0)

  // Human-friendly label
  const label = humanizeColumnName(numericCol)

  return {
    shouldChart: true,
    chartType,
    labels,
    values,
    label,
    labelCol,
    numericCol,
  }
}

/**
 * Convert "total_revenue" → "Total Revenue"
 */
function humanizeColumnName(col) {
  return String(col)
    .replace(/_/g, ' ')
    .replace(/\b\w/g, c => c.toUpperCase())
}

/**
 * Detect if user is asking to re-visualize the PREVIOUS message
 * E.g., "show that as a chart", "now visualize it", "show as bar chart"
 */
export function isFollowUpChartRequest(question) {
  const q = String(question || '').toLowerCase().trim()

  // Must reference "previous/that/it/this/above" in some way
  const hasReference = /\b(that|it|this|those|these|above|previous|earlier|last)\b/.test(q)

  // Must mention chart/visualize/graph
  const wantsChart = CHART_KEYWORDS.any.some(kw => q.includes(kw)) ||
                     CHART_KEYWORDS.bar.some(kw => q.includes(kw)) ||
                     CHART_KEYWORDS.pie.some(kw => q.includes(kw)) ||
                     CHART_KEYWORDS.line.some(kw => q.includes(kw))

  return hasReference && wantsChart
}
