// frontend/src/utils/signalUtils.js
export function useSignalService() {
  return {}  // placeholder — logika signal ada di backend
}

export function getSignalColor(signal) {
  const map = {
    STRONG_BUY:  '#22c55e',
    BUY:         '#4ade80',
    HOLD:        '#f59e0b',
    SELL:        '#f97316',
    STRONG_SELL: '#ef4444',
  }
  return map[signal] || '#a09db8'
}

export function getSignalTier(signal) {
  if (!signal) return 'neutral'
  if (signal === 'STRONG_BUY' || signal === 'BUY') return 'bullish'
  if (signal === 'STRONG_SELL' || signal === 'SELL') return 'bearish'
  return 'neutral'
}

export function scoreToTier(score) {
  if (score >= 65) return 'bull'
  if (score >= 40) return 'neutral'
  return 'bear'
}

export function formatDate(isoStr) {
  if (!isoStr) return '—'
  try {
    return new Date(isoStr).toLocaleDateString('id-ID', {
      day: '2-digit', month: 'short', year: 'numeric'
    })
  } catch { return isoStr }
}
