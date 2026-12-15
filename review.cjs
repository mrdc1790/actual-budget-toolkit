const api = require('@actual-app/api');
const fs = require('node:fs/promises');
const os = require('node:os');
const path = require('node:path');

async function review(archive, month) {
  if (!archive || !/^\d{4}-(0[1-9]|1[0-2])$/.test(month ?? '')) {
    throw new Error('Usage: node review.cjs EXPORT.zip YYYY-MM');
  }
  const scratch = await fs.mkdtemp(path.join(os.tmpdir(), 'actual-review-'));
  try {
    await api.init({ dataDir: scratch });
    try {
      await api.importBudget(path.resolve(archive));
      const budget = await api.getBudgetMonth(month);
      const categories = budget.categoryGroups.filter(group => !group.is_income)
        .flatMap(group => group.categories.map(({ id, name, budgeted, spent, balance }) => ({ id, name, budgeted, spent, balance })));
      const definitions = await api.runQuery(api.q('categories').select(['id', 'goal_def']));
      const graphical = new Map(definitions.data.filter(row => row.goal_def)
        .map(row => [row.id, JSON.parse(row.goal_def)]));
      const goals = [];
      for (const category of categories) {
        const id = category.id;
        const definition = graphical.get(id);
        if (!definition) continue;
        let projected = null;
        try { projected = await api.getCategoryTemplateAmount(month, id); } catch {}
        const gap = Number.isSafeInteger(projected) ? Math.max(0, projected - category.budgeted) : null;
        goals.push({ name: category.name, projected, gap });
      }
      return { month, toBudget: budget.toBudget, negativeCategories: categories.filter(row => row.balance < 0),
        goalGaps: goals.filter(row => row.gap > 0), unevaluatedGoals: goals.filter(row => row.gap === null),
        graphicalCount: categories.filter(row => graphical.has(row.id)).length, categories };
    } finally {
      await api.shutdown();
    }
  } finally {
    await fs.rm(scratch, { recursive: true, force: true });
  }
}

if (require.main === module) {
  review(...process.argv.slice(2))
    .then(result => console.log(JSON.stringify(result, null, 2)))
    .catch(error => { console.error(error.message); process.exitCode = 1; });
}
module.exports = { review };
