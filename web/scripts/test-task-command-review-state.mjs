import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const read = (path) => readFileSync(resolve(__dirname, path), 'utf8');

const apiSource = read('../src/api/modules/commands.ts');
const workspaceSource = read('../src/views/command-management/workspace.tsx');

const checks = [
  {
    name: 'task command API exposes admin-controlled isUploaded state',
    ok: /export type TaskCommandRecord = \{[\s\S]*isUploaded: boolean;/.test(apiSource),
  },
  {
    name: 'task command create/update payload does not allow writing isUploaded',
    ok: /export type TaskCommandPayload = \{[\s\S]*tasks: TaskCommandStepPayload\[\];[\s\S]*\};/.test(apiSource) &&
      !/export type TaskCommandPayload = \{[\s\S]*isUploaded/.test(apiSource),
  },
  {
    name: 'workspace renders pending review tag beside active state',
    ok: workspaceSource.includes("item.isUploaded ? '已审核通过' : '待审核'") &&
      workspaceSource.includes("item.isUploaded ? 'green' : 'gold'"),
  },
  {
    name: 'creating a task command shows the admin review confirmation dialog',
    ok: workspaceSource.includes('Modal.success') &&
      workspaceSource.includes('等待管理员审核') &&
      workspaceSource.includes('审核通过后'),
  },
];

const failures = checks.filter((check) => !check.ok);

if (failures.length > 0) {
  console.error(`task command review state checks failed: ${failures.length}/${checks.length}`);
  for (const failure of failures) {
    console.error(`- ${failure.name}`);
  }
  process.exit(1);
}

console.log(`task command review state checks passed: ${checks.length}/${checks.length}`);
