const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const os = require('node:os');
const { test } = require('node:test');
const api = require('@actual-app/api');
const { review } = require('../review.cjs');

test('imports and reads a disposable fictional budget', async () => {
  const scratch = await fs.mkdtemp(path.join(os.tmpdir(), 'actual-fixture-'));
  try {
    const month = new Date().toISOString().slice(0, 7);
    const archive = path.join(scratch, 'fictional.zip');
    await api.init({ dataDir: scratch });
    try {
      await api.internal.send('create-budget', { budgetName: 'Fictional household', avoidUpload: true });
      const group = await api.createCategoryGroup({ name: 'Example envelopes' });
      const category = await api.createCategory({ name: 'Bike maintenance', group_id: group });
      const refill = await api.createCategory({ name: 'Pet supplies', group_id: group });
      const reserve = await api.createCategory({ name: 'Veterinary reserve', group_id: group });
      await api.setBudgetAmount(month, category, 2400);
      await api.setBudgetAmount(month, refill, 1500);
      await api.setBudgetAmount(month, reserve, 2500);
      await fs.writeFile(archive, await api.exportBudget());
    } finally { await api.shutdown(); }
    const before = await fs.readFile(archive);
    const report = await review(archive, month);
    assert.equal(report.categories.find(row => row.name === 'Bike maintenance').budgeted, 2400);
    assert.equal(report.graphicalCount, 0);
    assert.deepEqual(report.negativeCategories, []);
    assert.deepEqual(report.goalGaps, []);
    assert.deepEqual(await fs.readFile(archive), before);
    await assert.rejects(review(archive, '2026-99'), /Usage/);
  } finally { await fs.rm(scratch, { recursive: true, force: true }); }
});
