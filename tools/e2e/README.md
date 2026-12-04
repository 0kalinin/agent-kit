# Общий e2e-harness (fallback)

`<KIT>` — путь к agent-kit (например `C:/Users/fiute/Projects/agent-kit`). Перед первым запуском: `npm ci` в этой папке.

Используется e2e-tester, только если в проекте нет своего e2e-набора, указанного в CLAUDE.md.
`playwright-core` без скачивания браузеров, запуск в установленном Chrome.

Сценарий — `.claude/work/<ISSUE-ID>/e2e/run.mjs`:

```js
import { openStand } from 'file:///<KIT>/tools/e2e/harness.mjs';
const outDir = new URL('.', import.meta.url).pathname.slice(1);
const s = await openStand({ baseURL: 'https://localhost:5001', outDir });
try {
  await s.page.goto('/orders');
  // логин, шаги сценария...
  await s.shot('AC-1-order-created', s.page.getByText('Заказ создан'));
} finally {
  console.log(JSON.stringify({ problems: s.problems }, null, 1));
  await s.close();
}
```

Запуск: `node .claude/work/<ISSUE-ID>/e2e/run.mjs`. Для отладки — `openStand({ ..., headed: true })`.
Обновление: `cd <KIT>/tools/e2e && npm i playwright-core@latest`.
