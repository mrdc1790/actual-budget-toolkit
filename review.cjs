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
        .flatMap(group => group.categories)
        .map(({ name, budgeted, spent, balance }) => ({ name, budgeted, spent, balance }));
      return { month, toBudget: budget.toBudget, categories };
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
