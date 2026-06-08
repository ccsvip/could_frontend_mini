import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const workspaceSource = readFileSync(resolve(__dirname, '../src/views/command-management/workspace.tsx'), 'utf8');

const assert = (condition, message) => {
  if (!condition) {
    throw new Error(message);
  }
};

assert(
  workspaceSource.includes("type CommandGroupTypeFilter = CommandGroupRecord['groupType'] | 'all';"),
  'workspace must model the left group type filter explicitly',
);

assert(
  workspaceSource.includes("const [groupTypeFilter, setGroupTypeFilter] = useState<CommandGroupTypeFilter>('all');"),
  'workspace must keep the left group type filter in local state',
);

assert(
  workspaceSource.includes("const matchesType = groupTypeFilter === 'all' || item.groupType === groupTypeFilter;") &&
    workspaceSource.includes('return matchesType && matchesKeyword;'),
  'left group cards must combine type filtering with keyword filtering',
);

assert(
  workspaceSource.includes('setGroupTypeFilter(routePreferredType);'),
  'route-specific command pages must switch the left group filter to their command type',
);

assert(
  workspaceSource.includes('if (filteredGroups.some((item) => item.id === selectedGroupId)) return;') &&
    workspaceSource.includes('setSelectedGroupId(filteredGroups[0]?.id ?? null);'),
  'selected group must follow the visible filtered group list',
);

assert(
  workspaceSource.includes('<Segmented<CommandGroupTypeFilter>') &&
    workspaceSource.includes('value={groupTypeFilter}') &&
    workspaceSource.includes('onChange={(value) => {') &&
    workspaceSource.includes('setGroupTypeFilter(value);') &&
    workspaceSource.includes("setGroupKeyword('');"),
  'left sidebar must render a segmented type switcher that resets list context on change',
);

assert(
  workspaceSource.includes('xl:grid-cols-[24%_minmax(0,1fr)]'),
  'left sidebar must use a percentage desktop width so large and small monitors keep the same visual ratio',
);
