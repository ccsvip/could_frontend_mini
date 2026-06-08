import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const workspaceSource = readFileSync(resolve(__dirname, '../src/views/command-management/workspace.tsx'), 'utf8');
const loadCommandsStart = workspaceSource.indexOf('const loadCommands = useCallback');
const loadCommandsEnd = workspaceSource.indexOf('const loadTaskLookups = useCallback', loadCommandsStart);
const loadCommandsSource = workspaceSource.slice(loadCommandsStart, loadCommandsEnd);

const assert = (condition, message) => {
  if (!condition) {
    throw new Error(message);
  }
};

assert(
  workspaceSource.includes('const commandSearchScope: CommandGroupTypeFilter = routePreferredType ?? groupTypeFilter;') &&
    workspaceSource.includes('const isGlobalCommandSearch = commandSearchKeyword.length > 0;'),
  'workspace must derive a global command search state from the command keyword',
);

assert(
  loadCommandsSource.includes("fetchControlCommands({ page: nextPage, pageSize: LOOKUP_PAGE_SIZE, keyword, isActive: 'all' })") &&
    loadCommandsSource.includes("fetchTaskCommands({ page: nextPage, pageSize: LOOKUP_PAGE_SIZE, keyword, isActive: 'all' })"),
  'global command search must query command APIs without the current group_id',
);

assert(
  workspaceSource.includes('renderGlobalCommandCards()') &&
    workspaceSource.includes("description=\"暂无匹配指令\""),
  'workspace must render a dedicated global search result state',
);

assert(
  workspaceSource.includes("所属：{item.groupName || '-'}"),
  'global command results must show the matched command group name',
);
