// Live budget variance preview helper
function calculateBudgetRemaining(estimated, spent) {
  const est = parseFloat(estimated) || 0;
  const sp = parseFloat(spent) || 0;
  return Math.max(est - sp, 0);
}
